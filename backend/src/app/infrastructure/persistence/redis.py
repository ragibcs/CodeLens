"""Async Redis connection pool management and connectivity health checks."""

import asyncio
from collections.abc import AsyncGenerator

from redis.asyncio import Redis, from_url

from app.infrastructure.config.settings import Settings, get_settings

_redis_client: Redis | None = None


def init_redis(settings: Settings | None = None) -> Redis:
    """Initializes the global async Redis client."""
    global _redis_client

    if settings is None:
        settings = get_settings()

    if _redis_client is None:
        _redis_client = from_url(  # type: ignore[no-untyped-call]
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=False,
        )

    return _redis_client


async def get_redis_client() -> AsyncGenerator[Redis, None]:
    """FastAPI dependency that yields the async Redis client."""
    client = init_redis()
    yield client


async def check_redis_connection(
    redis_client: Redis, timeout_seconds: float = 2.0
) -> bool:
    """Executes PING on Redis client with a timeout to verify connectivity."""
    try:
        async with asyncio.timeout(timeout_seconds):
            pong = await redis_client.ping()
            return bool(pong)
    except Exception:
        return False
