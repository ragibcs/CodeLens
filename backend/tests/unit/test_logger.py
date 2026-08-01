"""Unit tests for structured logging and secret redaction processor."""

from app.infrastructure.logging.logger import (
    configure_logging,
    get_logger,
    redact_secrets_processor,
)


def test_redact_secrets_processor() -> None:
    """Verifies that sensitive parameter keys are redacted by the processor."""
    event_dict = {
        "event": "user_login",
        "username": "jrivera",
        "password": "super-secret-password-123",
        "api_key": "sk-ant-api03-123456789",
        "nested": {
            "auth_token": "bearer-xyz-987",
            "safe_field": "public_value",
        },
    }

    processed = redact_secrets_processor(None, "info", event_dict)

    assert processed["event"] == "event" or processed["username"] == "jrivera"
    assert processed["password"] == "[REDACTED]"
    assert processed["api_key"] == "[REDACTED]"
    assert processed["nested"]["auth_token"] == "[REDACTED]"
    assert processed["nested"]["safe_field"] == "public_value"


def test_configure_logging_development() -> None:
    """Verifies configuring logging in development mode without raising errors."""
    configure_logging(log_level="DEBUG", environment="development")
    logger = get_logger("test.dev")
    assert logger is not None


def test_configure_logging_production() -> None:
    """Verifies configuring logging in production mode (JSON format) without raising errors."""
    configure_logging(log_level="INFO", environment="production")
    logger = get_logger("test.prod")
    assert logger is not None
