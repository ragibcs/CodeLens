"""Unit tests for AuthService using a fake OAuthProviderPort."""

import uuid
from typing import Optional
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.application.services.auth_service import AuthService, TokenReuseBreachError
from app.domain.ports.oauth_provider import OAuthProviderPort, OAuthUserProfile
from app.infrastructure.config.settings import Settings
from app.infrastructure.persistence.models import Base
from app.infrastructure.security.token_service import TokenError


class FakeOAuthProvider(OAuthProviderPort):
    """Fake OAuth provider for unit testing without external GitHub API calls."""

    def __init__(self, profile: OAuthUserProfile | None = None) -> None:
        self.profile = profile or OAuthUserProfile(
            github_user_id=12345,
            username="testuser",
            email="test@example.com",
            avatar_url="http://avatar.example.com",
        )

    def get_authorization_url(self, state: str) -> str:
        return f"http://fakeauth.com?state={state}"

    async def exchange_code_for_user_profile(self, code: str) -> OAuthUserProfile:
        if code == "invalid_code":
            raise ValueError("Invalid OAuth code")
        return self.profile


@pytest.fixture
async def db_session() -> AsyncSession:  # type: ignore[misc]
    """Creates in-memory SQLite database session for auth service testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_authenticate_with_github_creates_user_and_tokens(db_session: AsyncSession) -> None:
    """Verifies that authenticating with GitHub creates a new User and issues a token pair."""
    fake_provider = FakeOAuthProvider()
    auth_service = AuthService(db_session=db_session, oauth_provider=fake_provider)

    user, tokens = await auth_service.authenticate_with_github("valid_code")

    assert user.github_user_id == 12345
    assert user.username == "testuser"
    assert tokens.access_token is not None
    assert tokens.refresh_token is not None


@pytest.mark.asyncio
async def test_refresh_token_rotation_and_breach_detection(db_session: AsyncSession) -> None:
    """Verifies token rotation and breach detection family revocation on reuse attempt."""
    fake_provider = FakeOAuthProvider()
    auth_service = AuthService(db_session=db_session, oauth_provider=fake_provider)

    # 1. Login to get initial tokens
    user, tokens1 = await auth_service.authenticate_with_github("valid_code")
    raw_refresh_1 = tokens1.refresh_token

    # 2. Rotate refresh token (success)
    tokens2 = await auth_service.refresh_access_token(raw_refresh_1)
    raw_refresh_2 = tokens2.refresh_token

    assert raw_refresh_1 != raw_refresh_2

    # 3. Attempt to REUSE raw_refresh_1 (Breach Detection)
    with pytest.raises(TokenReuseBreachError, match="Refresh token reuse detected"):
        await auth_service.refresh_access_token(raw_refresh_1)

    # 4. Confirm that even raw_refresh_2 is now revoked due to family revocation
    with pytest.raises(TokenError, match="Refresh token reuse detected|expired|Invalid"):
        await auth_service.refresh_access_token(raw_refresh_2)
