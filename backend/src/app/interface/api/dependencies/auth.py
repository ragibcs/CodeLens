"""FastAPI Dependencies for JWT Authentication and Role-Based Access Control (RBAC)."""

import uuid
from collections.abc import Callable
from typing import Any

import structlog
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import CurrentUser
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.db import get_db_session
from app.infrastructure.persistence.models.organization import (
    OrganizationMember,
    OrganizationRole,
)
from app.infrastructure.persistence.models.user import User
from app.infrastructure.security.token_service import TokenError, TokenService

logger = structlog.get_logger("api.dependencies.auth")

security_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security_bearer),
    db_session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> CurrentUser:
    """FastAPI dependency validating JWT bearer token and returning CurrentUser domain context."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Bearer authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_service = TokenService(settings)
    try:
        payload = token_service.decode_access_token(credentials.credentials)
        user_id = uuid.UUID(payload["sub"])
    except (TokenError, KeyError, ValueError) as e:
        logger.warning("JWT validation failed in get_current_user dependency", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Fetch User entity
    user = await db_session.get(User, user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or not found",
        )

    # Fetch User's Organization Membership Roles (single query)
    stmt = select(OrganizationMember).where(OrganizationMember.user_id == user.id)
    result = await db_session.execute(stmt)
    memberships = result.scalars().all()

    roles_map: dict[uuid.UUID, OrganizationRole] = {
        m.organization_id: m.role for m in memberships
    }

    return CurrentUser(
        user_id=user.id,
        github_user_id=user.github_user_id,
        username=user.username,
        email=user.email,
        organization_roles=roles_map,
    )


def require_role(*allowed_roles: OrganizationRole) -> Callable[..., Any]:
    """Dependency factory enforcing RBAC role permissions for an organization."""

    async def _role_checker(
        organization_id: uuid.UUID = Header(..., alias="X-Organization-ID"),
        current_user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        user_role = current_user.organization_roles.get(organization_id)
        if not user_role or user_role not in allowed_roles:
            logger.warning(
                "RBAC Authorization Denied",
                user_id=str(current_user.user_id),
                org_id=str(organization_id),
                required_roles=[r.value for r in allowed_roles],
                actual_role=user_role.value if user_role else None,
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Action requires one of the following organization roles: {[r.value for r in allowed_roles]}",
            )
        return current_user

    return _role_checker
