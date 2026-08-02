"""Unit tests for Pydantic Settings configuration and validation."""

import pytest

from app.infrastructure.config.settings import ConfigError, Settings


def test_settings_default_values() -> None:
    """Verifies default setting values in development environment."""
    settings = Settings(_env_file=None)
    assert settings.ENVIRONMENT == "development"
    assert settings.LOG_LEVEL == "INFO"
    assert "postgresql+asyncpg://" in settings.DATABASE_URL
    assert settings.CORS_ORIGINS == ["http://localhost:3000", "http://127.0.0.1:3000"]


def test_cors_origins_comma_separated_parsing() -> None:
    """Verifies comma-separated string parsing for CORS_ORIGINS."""
    settings = Settings(
        _env_file=None,
        CORS_ORIGINS="http://example.com, https://app.codelens.io"  # type: ignore[arg-type]
    )
    assert settings.CORS_ORIGINS == [
        "http://example.com",
        "https://app.codelens.io",
    ]


def test_database_url_driver_fixup() -> None:
    """Verifies that postgresql:// prefix is converted to postgresql+asyncpg://."""
    settings = Settings(_env_file=None, DATABASE_URL="postgresql://user:pass@localhost:5432/db")
    assert settings.DATABASE_URL == "postgresql+asyncpg://user:pass@localhost:5432/db"


def test_invalid_database_url_driver_raises_config_error() -> None:
    """Verifies that an unsupported database URL driver raises ConfigError."""
    with pytest.raises((ConfigError, ValueError), match="DATABASE_URL must use asyncpg driver"):
        Settings(_env_file=None, DATABASE_URL="mysql://user:pass@localhost:3306/db")


def test_production_weak_secret_key_raises_config_error() -> None:
    """Verifies that weak or default SECRET_KEY in production raises ConfigError."""
    with pytest.raises((ConfigError, ValueError), match="SECRET_KEY must be a secure random key"):
        Settings(
            _env_file=None,
            ENVIRONMENT="production",
            SECRET_KEY="change-me-to-a-secure-random-secret-key-32-chars-min",
        )

    with pytest.raises((ConfigError, ValueError), match="SECRET_KEY must be a secure random key"):
        Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY="short-secret")


def test_production_valid_secret_key() -> None:
    """Verifies that a valid 32+ character secret key passes validation in production."""
    valid_key = "a_very_long_secure_production_secret_key_123456789"
    settings = Settings(_env_file=None, ENVIRONMENT="production", SECRET_KEY=valid_key)
    assert valid_key == settings.SECRET_KEY
