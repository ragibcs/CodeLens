"""Async SQLAlchemy database engine, session management, and connectivity checks."""

import asyncio
from collections.abc import AsyncGenerator
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.infrastructure.config.settings import Settings, get_settings

_engine: AsyncEngine | None = None
_async_session_factory: async_sessionmaker[AsyncSession] | None = None


def init_db(settings: Settings | None = None) -> AsyncEngine:
    """Initializes the global async SQLAlchemy engine and session factory."""
    global _engine, _async_session_factory

    if settings is None:
        settings = get_settings()

    if _engine is None:
        # Configure pooling options for PostgreSQL asyncpg
        engine_kwargs: dict[str, Any] = {
            "echo": settings.ENVIRONMENT == "development",
            "future": True,
        }

        if settings.DATABASE_URL.startswith("postgresql"):
            engine_kwargs.update(
                {
                    "pool_size": settings.DB_POOL_SIZE,
                    "max_overflow": settings.DB_MAX_OVERFLOW,
                    "pool_timeout": settings.DB_POOL_TIMEOUT,
                    "pool_pre_ping": True,
                }
            )

        _engine = create_async_engine(settings.DATABASE_URL, **engine_kwargs)
        _async_session_factory = async_sessionmaker(
            bind=_engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

    return _engine


def get_async_session_factory() -> async_sessionmaker[AsyncSession]:
    """Returns the initialized async session factory."""
    global _async_session_factory
    if _async_session_factory is None:
        init_db()
        assert _async_session_factory is not None
    return _async_session_factory


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an async database session per request."""
    session_factory = get_async_session_factory()
    async with session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def check_database_connection(
    session: AsyncSession, timeout_seconds: float = 2.0
) -> bool:
    """Executes SELECT 1 on database session with a timeout to verify connectivity."""
    try:
        async with asyncio.timeout(timeout_seconds):
            result = await session.execute(text("SELECT 1"))
            return result.scalar() == 1
    except Exception:
        return False
