"""Auth Application Service implementing OAuth authentication, Token Refresh rotation, and Logout."""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import structlog
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.ports.oauth_provider import OAuthProviderPort, OAuthUserProfile
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.refresh_token import RefreshToken
from app.infrastructure.persistence.models.user import User
from app.infrastructure.security.token_service import TokenError, TokenService

logger = structlog.get_logger("application.auth_service")


class AuthError(ValueError):
    """Exception raised for authentication service failures."""

    pass


class TokenReuseBreachError(AuthError):
    """Exception raised when a revoked refresh token is replayed, triggering token family revocation."""

    pass


@dataclass(frozen=True)
class AuthTokenPair:
    """Contains issued raw access token and raw refresh token."""

    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in_seconds: int = 900


class AuthService:
    """Application service for user authentication and session management."""

    def __init__(
        self,
        db_session: AsyncSession,
        oauth_provider: OAuthProviderPort,
        token_service: TokenService | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._db = db_session
        self._oauth_provider = oauth_provider
        self._token_service = token_service or TokenService(settings)
        self._settings = settings or get_settings()

    async def authenticate_with_github(self, code: str) -> tuple[User, AuthTokenPair]:
        """Exchanges GitHub OAuth code, synchronizes user profile, and issues new token family."""
        profile: OAuthUserProfile = await self._oauth_provider.exchange_code_for_user_profile(code)

        # Upsert User
        stmt = select(User).where(User.github_user_id == profile.github_user_id)
        result = await self._db.execute(stmt)
        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                github_user_id=profile.github_user_id,
                username=profile.username,
                email=profile.email,
                avatar_url=profile.avatar_url,
                is_active=True,
            )
            self._db.add(user)
            await self._db.flush()
            logger.info("Created new user account from GitHub OAuth", user_id=str(user.id), username=user.username)
        else:
            user.username = profile.username
            user.email = profile.email
            user.avatar_url = profile.avatar_url
            await self._db.flush()
            logger.info("Synchronized existing user profile from GitHub OAuth", user_id=str(user.id))

        if not user.is_active:
            raise AuthError("User account has been deactivated.")

        # Issue Tokens
        tokens = await self._issue_token_family(user=user)
        await self._db.commit()
        return user, tokens

    async def refresh_access_token(self, raw_refresh_token: str) -> AuthTokenPair:
        """Rotates refresh token and issues new access token. Revokes family on breach detection."""
        token_hash = self._token_service.hash_refresh_token(raw_refresh_token)

        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        result = await self._db.execute(stmt)
        token_record = result.scalar_one_or_none()

        if token_record is None:
            logger.warning("Refresh attempt with non-existent token hash")
            raise TokenError("Invalid refresh token")

        # Reuse Breach Detection
        if token_record.revoked_at is not None:
            logger.error(
                "TOKEN REUSE BREACH DETECTED: Revoking entire token family",
                family_id=str(token_record.family_id),
                user_id=str(token_record.user_id),
            )
            # Revoke all tokens in family
            await self._db.execute(
                update(RefreshToken)
                .where(RefreshToken.family_id == token_record.family_id)
                .values(revoked_at=datetime.now(UTC))
            )
            await self._db.commit()
            raise TokenReuseBreachError("Security alert: Refresh token reuse detected. Session invalidated.")

        # Check Expiration
        expires_at = (
            token_record.expires_at.replace(tzinfo=UTC)
            if token_record.expires_at.tzinfo is None
            else token_record.expires_at
        )
        if expires_at < datetime.now(UTC):
            logger.info("Refresh attempt with expired refresh token", token_id=str(token_record.id))
            raise TokenError("Refresh token has expired")

        # Fetch User
        user = await self._db.get(User, token_record.user_id)
        if user is None or not user.is_active:
            raise AuthError("User account is inactive or not found")

        # Revoke current token
        token_record.revoked_at = datetime.now(UTC)
        await self._db.flush()

        # Issue new child token in same family
        raw_new_refresh = self._token_service.generate_raw_refresh_token()
        new_hash = self._token_service.hash_refresh_token(raw_new_refresh)
        expires_at = datetime.now(UTC) + timedelta(days=self._settings.REFRESH_TOKEN_EXPIRE_DAYS)

        new_record = RefreshToken(
            id=uuid.uuid4(),
            user_id=user.id,
            token_hash=new_hash,
            family_id=token_record.family_id,
            expires_at=expires_at,
        )
        self._db.add(new_record)

        new_access_token = self._token_service.create_access_token(
            user_id=user.id,
            github_user_id=user.github_user_id,
            username=user.username,
        )

        await self._db.commit()
        return AuthTokenPair(
            access_token=new_access_token,
            refresh_token=raw_new_refresh,
            expires_in_seconds=self._settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

    async def logout(self, raw_refresh_token: str) -> None:
        """Revokes the target refresh token upon user logout."""
        token_hash = self._token_service.hash_refresh_token(raw_refresh_token)
        stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        result = await self._db.execute(stmt)
        token_record = result.scalar_one_or_none()

        if token_record and token_record.revoked_at is None:
            token_record.revoked_at = datetime.now(UTC)
            await self._db.commit()
            logger.info("Successfully revoked refresh token on logout", user_id=str(token_record.user_id))

    async def _issue_token_family(self, user: User) -> AuthTokenPair:
        """Helper creating a fresh token family with new family_id."""
        family_id = uuid.uuid4()
        raw_refresh = self._token_service.generate_raw_refresh_token()
        refresh_hash = self._token_service.hash_refresh_token(raw_refresh)
        expires_at = datetime.now(UTC) + timedelta(days=self._settings.REFRESH_TOKEN_EXPIRE_DAYS)

        refresh_record = RefreshToken(
            id=uuid.uuid4(),
            user_id=user.id,
            token_hash=refresh_hash,
            family_id=family_id,
            expires_at=expires_at,
        )
        self._db.add(refresh_record)

        access_token = self._token_service.create_access_token(
            user_id=user.id,
            github_user_id=user.github_user_id,
            username=user.username,
        )

        return AuthTokenPair(
            access_token=access_token,
            refresh_token=raw_refresh,
            expires_in_seconds=self._settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
