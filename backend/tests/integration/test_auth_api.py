"""Integration tests for Auth API endpoints and RBAC require_role enforcement."""

from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, patch

import pytest
from fastapi import APIRouter, Depends
from httpx import ASGITransport, AsyncClient
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.domain.entities.user import CurrentUser
from app.domain.ports.oauth_provider import OAuthUserProfile
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.db import get_db_session
from app.infrastructure.persistence.models import (
    Base,
    Organization,
    OrganizationMember,
    OrganizationRole,
    User,
)
from app.infrastructure.persistence.redis import get_redis_client
from app.interface.api.dependencies.auth import require_role
from app.interface.api.main import create_app

# Test Router for RBAC route verification
test_rbac_router = APIRouter(prefix="/test-rbac", tags=["Test RBAC"])


@test_rbac_router.get("/admin-only")
async def admin_only_route(
    current_user: CurrentUser = Depends(require_role(OrganizationRole.ADMIN)),
) -> dict[str, str]:
    return {"message": "Admin access granted"}


@pytest.fixture
async def test_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Creates a temporary in-memory SQLite database session for integration tests."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.fixture
def mock_redis() -> AsyncMock:
    """Mock Redis client for CSRF state validation."""
    redis = AsyncMock(spec=Redis)
    redis.setex = AsyncMock(return_value=True)
    redis.delete = AsyncMock(return_value=1)  # State valid and consumed
    redis.get = AsyncMock(return_value=b"valid")
    return redis


@pytest.fixture
async def async_auth_client(
    test_db_session: AsyncSession, mock_redis: AsyncMock
) -> AsyncGenerator[AsyncClient, None]:
    """Provides HTTP AsyncClient wired with test DB and Redis overrides."""
    settings = Settings(
        _env_file=None,
        ENVIRONMENT="testing",
        SECRET_KEY="test-secret-key-that-is-at-least-32-chars-long-12345",
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
    )
    app = create_app(settings)
    app.include_router(test_rbac_router, prefix="/api/v1")

    # Override DB, Redis, and Settings dependencies
    app.dependency_overrides[get_db_session] = lambda: test_db_session
    app.dependency_overrides[get_redis_client] = lambda: mock_redis
    app.dependency_overrides[get_settings] = lambda: settings

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        yield client


@pytest.mark.asyncio
async def test_github_login_redirect(async_auth_client: AsyncClient) -> None:
    """Verifies GET /api/v1/auth/github/login generates CSRF state and returns HTTP 307 redirect."""
    response = await async_auth_client.get("/api/v1/auth/github/login", follow_redirects=False)
    assert response.status_code == 307
    assert "https://github.com/login/oauth/authorize" in response.headers["location"]


@pytest.mark.asyncio
async def test_github_callback_success(async_auth_client: AsyncClient) -> None:
    """Verifies GET /api/v1/auth/github/callback exchanges code and returns JWT token pair."""
    fake_profile = OAuthUserProfile(
        github_user_id=777888,
        username="callbackuser",
        email="callback@acme.com",
        avatar_url="http://avatar.com",
    )

    with patch(
        "app.infrastructure.external.github_oauth_client.GitHubOAuthClient.exchange_code_for_user_profile",
        new=AsyncMock(return_value=fake_profile),
    ):
        response = await async_auth_client.get(
            "/api/v1/auth/github/callback?code=test_code_123&state=test_state_456"
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "Bearer"


@pytest.mark.asyncio
async def test_rbac_require_role_denies_viewer_and_allows_admin(
    async_auth_client: AsyncClient, test_db_session: AsyncSession
) -> None:
    """Verifies that require_role(ADMIN) denies VIEWER role (HTTP 403) and allows ADMIN role (HTTP 200)."""
    # 1. Setup Organization & Users
    org = Organization(name="RBAC Test Org", slug="rbac-test-org")
    admin_user = User(github_user_id=111, username="admin_user")
    viewer_user = User(github_user_id=222, username="viewer_user")
    test_db_session.add_all([org, admin_user, viewer_user])
    await test_db_session.flush()

    admin_member = OrganizationMember(
        organization_id=org.id, user_id=admin_user.id, role=OrganizationRole.ADMIN
    )
    viewer_member = OrganizationMember(
        organization_id=org.id, user_id=viewer_user.id, role=OrganizationRole.VIEWER
    )
    test_db_session.add_all([admin_member, viewer_member])
    await test_db_session.commit()

    # 2. Login as Viewer and attempt Admin endpoint -> HTTP 403
    from app.infrastructure.security.token_service import TokenService

    token_svc = TokenService(
        Settings(SECRET_KEY="test-secret-key-that-is-at-least-32-chars-long-12345")
    )

    viewer_jwt = token_svc.create_access_token(
        user_id=viewer_user.id, github_user_id=222, username="viewer_user"
    )

    resp_viewer = await async_auth_client.get(
        "/api/v1/test-rbac/admin-only",
        headers={
            "Authorization": f"Bearer {viewer_jwt}",
            "X-Organization-ID": str(org.id),
        },
    )
    assert resp_viewer.status_code == 403
    assert "Action requires one of the following organization roles" in resp_viewer.json()["detail"]

    # 3. Login as Admin and attempt Admin endpoint -> HTTP 200
    admin_jwt = token_svc.create_access_token(
        user_id=admin_user.id, github_user_id=111, username="admin_user"
    )

    resp_admin = await async_auth_client.get(
        "/api/v1/test-rbac/admin-only",
        headers={
            "Authorization": f"Bearer {admin_jwt}",
            "X-Organization-ID": str(org.id),
        },
    )
    assert resp_admin.status_code == 200
    assert resp_admin.json() == {"message": "Admin access granted"}
