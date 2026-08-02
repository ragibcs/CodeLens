"""Auth API router implementing GitHub OAuth login, callback, token refresh, logout, and current user profile endpoints."""

import secrets
import uuid
from typing import Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.services.auth_service import AuthService, AuthError, TokenReuseBreachError
from app.domain.entities.user import CurrentUser
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.external.github_oauth_client import GitHubOAuthClient
from app.infrastructure.persistence.db import get_db_session
from app.infrastructure.persistence.redis import get_redis_client
from app.interface.api.dependencies.auth import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RefreshTokenRequest(BaseModel):
    """Payload for refresh token request."""

    refresh_token: str = Field(..., description="Raw refresh token issued during login/refresh")


class LogoutRequest(BaseModel):
    """Payload for logout request."""

    refresh_token: str = Field(..., description="Raw refresh token to revoke")


class TokenResponse(BaseModel):
    """Authentication token response payload."""

    access_token: str = Field(..., description="JWT access token (~15 min validity)")
    refresh_token: str = Field(..., description="Rotated raw refresh token (~7 day validity)")
    token_type: str = Field("Bearer", description="Authorization header type")
    expires_in_seconds: int = Field(900, description="Access token expiration window in seconds")


class UserProfileResponse(BaseModel):
    """Authenticated user profile response payload."""

    user_id: uuid.UUID
    github_user_id: int
    username: str
    email: Optional[str]
    organization_roles: Dict[uuid.UUID, str]


@router.get(
    "/github/login",
    summary="Initiate GitHub OAuth SSO Login Flow",
    response_class=RedirectResponse,
    status_code=status.HTTP_307_TEMPORARY_REDIRECT,
)
async def github_login(
    redis_client: Redis[bytes] = Depends(get_redis_client),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    """Generates server-side state CSRF token and redirects user to GitHub OAuth authorize URL."""
    state = secrets.token_urlsafe(32)
    # Store CSRF state in Redis with 10 minute TTL
    await redis_client.setex(f"oauth_state:{state}", 600, "valid")

    client = GitHubOAuthClient(settings)
    auth_url = client.get_authorization_url(state=state)
    return RedirectResponse(url=auth_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@router.get(
    "/github/callback",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="GitHub OAuth Callback Handler",
)
async def github_callback(
    code: str = Query(..., description="Authorization code returned by GitHub"),
    state: str = Query(..., description="CSRF state parameter returned by GitHub"),
    db_session: AsyncSession = Depends(get_db_session),
    redis_client: Redis[bytes] = Depends(get_redis_client),
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    """Validates CSRF state parameter, exchanges code with GitHub, and returns token pair."""
    # Verify and consume state parameter
    state_key = f"oauth_state:{state}"
    is_valid = await redis_client.delete(state_key)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OAuth CSRF state parameter",
        )

    oauth_client = GitHubOAuthClient(settings)
    auth_service = AuthService(db_session, oauth_client, settings=settings)

    try:
        user, tokens = await auth_service.authenticate_with_github(code)
        return TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
            expires_in_seconds=tokens.expires_in_seconds,
        )
    except AuthError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Rotate Refresh Token & Issue Access Token",
)
async def refresh_tokens(
    body: RefreshTokenRequest,
    db_session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> TokenResponse:
    """Rotates refresh token and returns a new access/refresh token pair. Revokes family on breach."""
    oauth_client = GitHubOAuthClient(settings)
    auth_service = AuthService(db_session, oauth_client, settings=settings)

    try:
        tokens = await auth_service.refresh_access_token(body.refresh_token)
        return TokenResponse(
            access_token=tokens.access_token,
            refresh_token=tokens.refresh_token,
            token_type=tokens.token_type,
            expires_in_seconds=tokens.expires_in_seconds,
        )
    except TokenReuseBreachError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
    except (AuthError, ValueError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Refresh token invalid or expired: {str(e)}",
        )


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Revoke Active Refresh Token Session",
)
async def logout(
    body: LogoutRequest,
    db_session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> Dict[str, str]:
    """Revokes the submitted refresh token."""
    oauth_client = GitHubOAuthClient(settings)
    auth_service = AuthService(db_session, oauth_client, settings=settings)
    await auth_service.logout(body.refresh_token)
    return {"message": "Successfully logged out"}


@router.get(
    "/me",
    response_model=UserProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Authenticated User Profile & Organization Roles",
)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
) -> UserProfileResponse:
    """Returns current user identity and organization RBAC permissions."""
    return UserProfileResponse(
        user_id=current_user.user_id,
        github_user_id=current_user.github_user_id,
        username=current_user.username,
        email=current_user.email,
        organization_roles={org_id: role.value for org_id, role in current_user.organization_roles.items()},
    )
