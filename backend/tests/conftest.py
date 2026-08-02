"""Global pytest fixtures and configuration for backend tests."""

from collections.abc import AsyncGenerator

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    """Configures asyncio backend for pytest-asyncio."""
    return "asyncio"


@pytest.fixture
async def db_session_stub() -> AsyncGenerator[AsyncSession, None]:
    """Stub fixture for future async database session testing.

    Yields an async session connected to an in-memory SQLite database
    for unit testing repository layers without external PostgreSQL dependencies.
    """
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with session_factory() as session:
        yield session

    await engine.dispose()
