"""Structured logging setup using structlog with secret redaction and request correlation."""

import logging
import sys
from collections.abc import MutableMapping
from typing import Any, cast

import structlog
from structlog.types import Processor

SECRET_KEY_PATTERNS = {
    "key",
    "secret",
    "token",
    "password",
    "auth",
    "credential",
    "private_key",
    "api_key",
}


def redact_secrets_processor(
    logger: Any, method_name: str, event_dict: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """Structlog processor that recursively redacts sensitive fields matching secret patterns."""

    def _redact(data: Any) -> Any:
        if isinstance(data, dict):
            new_dict: dict[str, Any] = {}
            for k, v in data.items():
                lower_key = str(k).lower()
                if any(pattern in lower_key for pattern in SECRET_KEY_PATTERNS):
                    new_dict[k] = "[REDACTED]"
                else:
                    new_dict[k] = _redact(v)
            return new_dict
        elif isinstance(data, list):
            return [_redact(item) for item in data]
        return data

    from typing import cast
    result = _redact(dict(event_dict))
    return cast(MutableMapping[str, Any], result)


def configure_logging(log_level: str = "INFO", environment: str = "development") -> None:
    """Configures global structlog logging for production JSON or development console format."""
    level = getattr(logging, log_level.upper(), logging.INFO)

    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=level,
    )

    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        redact_secrets_processor,
    ]

    if environment in ("production", "staging"):
        renderer: Processor = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=True)

    structlog.configure(
        processors=shared_processors
        + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    root_logger = logging.getLogger()
    for handler in root_logger.handlers:
        handler.setFormatter(formatter)
        handler.setLevel(level)


def get_logger(name: str = "app") -> structlog.stdlib.BoundLogger:
    """Returns a bound structlog logger instance."""
    return cast(structlog.stdlib.BoundLogger, structlog.get_logger(name))
