"""Health check API router verifying database and Redis dependency status."""

import asyncio
from datetime import datetime, timezone
from typing import Dict
from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel, Field
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.db import check_database_connection, get_db_session
from app.infrastructure.persistence.redis import check_redis_connection, get_redis_client

router = APIRouter(tags=["Health"])


class HealthDependencies(BaseModel):
    """Dependency status breakdown."""

    database: str = Field(description="Database connection status ('healthy' or 'unhealthy')")
    redis: str = Field(description="Redis connection status ('healthy' or 'unhealthy')")


class HealthResponse(BaseModel):
    """Overall health check response envelope."""

    status: str = Field(description="Overall system status ('healthy' or 'degraded')")
    timestamp: str = Field(description="ISO-8601 UTC timestamp of check execution")
    dependencies: HealthDependencies = Field(description="Per-dependency status breakdown")


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Check API system and infrastructure dependency health",
)
async def check_health(
    response: Response,
    db_session: AsyncSession = Depends(get_db_session),
    redis_client: Redis[bytes] = Depends(get_redis_client),
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    """Executes live connectivity checks against PostgreSQL and Redis with configured timeouts."""
    timeout = settings.HEALTH_CHECK_TIMEOUT_SECONDS

    # Execute DB and Redis checks concurrently
    db_ok, redis_ok = await asyncio.gather(
        check_database_connection(db_session, timeout_seconds=timeout),
        check_redis_connection(redis_client, timeout_seconds=timeout),
        return_exceptions=True,
    )

    db_status = "healthy" if db_ok is True else "unhealthy"
    redis_status = "healthy" if redis_ok is True else "unhealthy"

    is_overall_healthy = db_status == "healthy" and redis_status == "healthy"
    overall_status = "healthy" if is_overall_healthy else "degraded"

    if not is_overall_healthy:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status=overall_status,
        timestamp=datetime.now(timezone.utc).isoformat(),
        dependencies=HealthDependencies(
            database=db_status,
            redis=redis_status,
        ),
    )
