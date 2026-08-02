"""Integration tests for the /api/v1/health endpoint and request-ID middleware."""

from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.infrastructure.config.settings import Settings
from app.interface.api.main import create_app
from app.interface.api.routers.health import (
    check_database_connection,
    check_redis_connection,
)


@pytest.fixture
def test_settings() -> Settings:
    """Provides Settings fixture for test environment."""
    return Settings(
        ENVIRONMENT="testing",
        LOG_LEVEL="DEBUG",
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        REDIS_URL="redis://localhost:6379/0",
    )


@pytest.fixture
async def async_client(test_settings: Settings) -> AsyncGenerator[AsyncClient, None]:
    """Provides AsyncClient configured with test application instance."""
    app = create_app(test_settings)
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        yield client


@pytest.mark.asyncio
async def test_health_endpoint_healthy(async_client: AsyncClient) -> None:
    """Verifies that /api/v1/health returns HTTP 200 and 'healthy' status when dependencies respond."""
    with patch(
        "app.interface.api.routers.health.check_database_connection",
        new=AsyncMock(return_value=True),
    ), patch(
        "app.interface.api.routers.health.check_redis_connection",
        new=AsyncMock(return_value=True),
    ):
        response = await async_client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["dependencies"]["database"] == "healthy"
        assert data["dependencies"]["redis"] == "healthy"
        assert "X-Request-ID" in response.headers


@pytest.mark.asyncio
async def test_health_endpoint_degraded_db_down(async_client: AsyncClient) -> None:
    """Verifies that /api/v1/health returns HTTP 503 and 'degraded' status when DB check fails."""
    with patch(
        "app.interface.api.routers.health.check_database_connection",
        new=AsyncMock(return_value=False),
    ), patch(
        "app.interface.api.routers.health.check_redis_connection",
        new=AsyncMock(return_value=True),
    ):
        response = await async_client.get("/api/v1/health")
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "degraded"
        assert data["dependencies"]["database"] == "unhealthy"
        assert data["dependencies"]["redis"] == "healthy"


@pytest.mark.asyncio
async def test_health_endpoint_degraded_redis_down(async_client: AsyncClient) -> None:
    """Verifies that /api/v1/health returns HTTP 503 and 'degraded' status when Redis check fails."""
    with patch(
        "app.interface.api.routers.health.check_database_connection",
        new=AsyncMock(return_value=True),
    ), patch(
        "app.interface.api.routers.health.check_redis_connection",
        new=AsyncMock(return_value=False),
    ):
        response = await async_client.get("/api/v1/health")
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "degraded"
        assert data["dependencies"]["database"] == "healthy"
        assert data["dependencies"]["redis"] == "unhealthy"


@pytest.mark.asyncio
async def test_request_id_middleware_propagation(async_client: AsyncClient) -> None:
    """Verifies that custom X-Request-ID headers are preserved and returned."""
    custom_id = "test-request-uuid-12345"
    with patch(
        "app.interface.api.routers.health.check_database_connection",
        new=AsyncMock(return_value=True),
    ), patch(
        "app.interface.api.routers.health.check_redis_connection",
        new=AsyncMock(return_value=True),
    ):
        response = await async_client.get(
            "/api/v1/health", headers={"X-Request-ID": custom_id}
        )
        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == custom_id


@pytest.mark.asyncio
async def test_check_database_connection_helper() -> None:
    """Verifies check_database_connection returns True on successful SELECT 1."""
    from unittest.mock import MagicMock
    mock_session = AsyncMock()
    mock_result = MagicMock()
    mock_result.scalar.return_value = 1
    mock_session.execute = AsyncMock(return_value=mock_result)

    res = await check_database_connection(mock_session, timeout_seconds=1.0)
    assert res is True


@pytest.mark.asyncio
async def test_check_redis_connection_helper() -> None:
    """Verifies check_redis_connection returns True on PING pong."""
    mock_redis = AsyncMock()
    mock_redis.ping.return_value = True

    res = await check_redis_connection(mock_redis, timeout_seconds=1.0)
    assert res is True
