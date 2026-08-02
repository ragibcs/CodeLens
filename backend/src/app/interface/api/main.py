"""FastAPI Application Factory composition root for AI Code Review Platform."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infrastructure.config.settings import ConfigError, Settings, get_settings
from app.infrastructure.logging.logger import configure_logging, get_logger
from app.infrastructure.persistence.db import init_db
from app.infrastructure.persistence.redis import init_redis
from app.interface.api.middleware import (
    config_exception_handler,
    global_exception_handler,
    request_id_middleware,
)
from app.interface.api.routers.auth import router as auth_router
from app.interface.api.routers.health import router as health_router
from app.interface.api.routers.webhooks import router as webhooks_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manages application startup and shutdown lifecycle hooks."""
    settings: Settings = app.state.settings
    configure_logging(log_level=settings.LOG_LEVEL, environment=settings.ENVIRONMENT)
    logger = get_logger("app.lifecycle")

    logger.info(
        "Booting backend service",
        environment=settings.ENVIRONMENT,
        log_level=settings.LOG_LEVEL,
    )

    # Initialize persistence pools at startup (non-blocking if DB/Redis currently offline)
    try:
        init_db(settings)
        init_redis(settings)
    except Exception as e:
        logger.warning(
            "Failed to connect to database or Redis at startup; app starting in degraded state",
            error=str(e),
        )

    yield

    logger.info("Shutting down backend service")


def create_app(settings: Settings | None = None) -> FastAPI:
    """Application factory that builds and configures the FastAPI instance."""
    if settings is None:
        settings = get_settings()

    app = FastAPI(
        title="AI Code Review Platform API",
        description="Enterprise AI-powered automated code review, static analysis, and compliance reporting platform.",
        version="0.1.0",
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
        lifespan=lifespan,
    )

    app.state.settings = settings

    # Wire Middleware
    app.middleware("http")(request_id_middleware)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Wire Exception Handlers
    app.add_exception_handler(ConfigError, config_exception_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, global_exception_handler)

    # Wire Routers
    app.include_router(health_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(webhooks_router, prefix="/api/v1")

    return app


# Global ASGI application instance for Uvicorn
app = create_app()
