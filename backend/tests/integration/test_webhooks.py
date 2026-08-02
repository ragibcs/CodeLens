"""Integration tests for GitHub Webhooks API router and idempotency enforcement."""

import hashlib
import hmac
import json
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.db import get_db_session
from app.infrastructure.persistence.models import Base
from app.interface.api.main import create_app


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        _env_file=None,
        ENVIRONMENT="testing",
        LOG_LEVEL="DEBUG",
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        REDIS_URL="redis://localhost:6379/0",
        GITHUB_WEBHOOK_SECRET="webhook_test_secret_321",
    )


@pytest.fixture
async def test_db_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def async_client(
    test_settings: Settings, test_db_engine: AsyncEngine
) -> AsyncGenerator[AsyncClient, None]:
    session_factory = async_sessionmaker(test_db_engine, expire_on_commit=False)

    async def override_get_db_session() -> AsyncGenerator[AsyncSession, None]:
        async with session_factory() as session:
            yield session

    app = create_app(test_settings)
    app.dependency_overrides[get_db_session] = override_get_db_session
    app.dependency_overrides[get_settings] = lambda: test_settings

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        yield client


def compute_signature(payload_bytes: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), msg=payload_bytes, digestmod=hashlib.sha256).hexdigest()
    return f"sha256={digest}"


@pytest.mark.asyncio
async def test_webhook_unauthorized_missing_signature(async_client: AsyncClient) -> None:
    response = await async_client.post(
        "/api/v1/webhooks/github",
        json={"action": "opened"},
        headers={"X-GitHub-Event": "pull_request", "X-GitHub-Delivery": "delivery-uuid-1"},
    )
    assert response.status_code == 401
    assert "Invalid or missing X-Hub-Signature-256 header" in response.json()["detail"]


@pytest.mark.asyncio
async def test_webhook_accepted_and_idempotent(
    async_client: AsyncClient, test_settings: Settings
) -> None:
    payload = {
        "action": "created",
        "installation": {"id": 123456},
        "repositories": [
            {
                "id": 999,
                "name": "repo-one",
                "full_name": "acme/repo-one",
                "private": False,
                "default_branch": "main",
                "owner": {"id": 555, "login": "acme"},
            }
        ],
    }
    raw_body = json.dumps(payload).encode("utf-8")
    sig = compute_signature(raw_body, test_settings.GITHUB_WEBHOOK_SECRET)
    headers = {
        "Content-Type": "application/json",
        "X-GitHub-Event": "installation",
        "X-GitHub-Delivery": "unique-delivery-uuid-100",
        "X-Hub-Signature-256": sig,
    }

    # First request -> Accepted
    res1 = await async_client.post("/api/v1/webhooks/github", content=raw_body, headers=headers)
    assert res1.status_code == 202
    assert res1.json()["status"] == "accepted"

    # Second request with same delivery ID -> Duplicate Ignored
    res2 = await async_client.post("/api/v1/webhooks/github", content=raw_body, headers=headers)
    assert res2.status_code == 202
    assert res2.json()["status"] == "duplicate_ignored"
