"""FastAPI Middleware for Request-ID propagation, correlation logging, and global exception handling."""

import uuid
from collections.abc import Awaitable, Callable

import structlog
from fastapi import Request, Response, status
from fastapi.responses import JSONResponse

from app.infrastructure.config.settings import ConfigError

logger = structlog.get_logger("api.middleware")


async def request_id_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Generates or propagates X-Request-ID header and binds it to structlog context."""
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


async def config_exception_handler(request: Request, exc: ConfigError) -> JSONResponse:
    """Handles ConfigError startup and settings validation failures."""
    request_id = structlog.contextvars.get_contextvars().get("request_id", "unknown")
    logger.error("Configuration error encountered", error=str(exc), request_id=request_id)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "CONFIG_ERROR",
                "message": str(exc),
                "request_id": request_id,
            }
        },
    )


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catches all unhandled exceptions, logs with request_id context, and returns standard error envelope."""
    request_id = structlog.contextvars.get_contextvars().get("request_id", "unknown")
    logger.exception(
        "Unhandled server error",
        error=str(exc),
        exc_type=type(exc).__name__,
        request_id=request_id,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unhandled internal server error occurred.",
                "request_id": request_id,
            }
        },
    )
