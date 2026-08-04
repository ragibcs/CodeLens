"""Application configuration and environment settings using Pydantic Settings."""

from functools import lru_cache
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ConfigError(ValueError):
    """Exception raised when application configuration or required secrets are invalid."""

    pass


class Settings(BaseSettings):
    """Application settings loaded from environment variables and .env files."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Runtime Environment
    ENVIRONMENT: str = Field(default="development", description="Runtime environment")
    LOG_LEVEL: str = Field(default="INFO", description="Log level")

    # Application Security & Auth
    SECRET_KEY: str = Field(
        default="change-me-to-a-secure-random-secret-key-32-chars-min",
        description="JWT secret key",
    )
    JWT_ALGORITHM: str = Field(default="HS256", description="JWT signing algorithm")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=15, description="Access token expiration in minutes"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7, description="Refresh token expiration in days"
    )

    # External Integrations
    ANTHROPIC_API_KEY: str = Field(
        default="sk-ant-api03-placeholder-key", description="Anthropic API key"
    )
    GITHUB_CLIENT_ID: str = Field(default="", description="GitHub OAuth Client ID")
    GITHUB_CLIENT_SECRET: str = Field(
        default="", description="GitHub OAuth Client Secret"
    )
    GITHUB_OAUTH_REDIRECT_URI: str = Field(
        default="http://localhost:8000/api/v1/auth/github/callback",
        description="GitHub OAuth redirect URI",
    )
    GITHUB_APP_ID: int = Field(default=0, description="GitHub App ID")
    GITHUB_APP_PRIVATE_KEY: str = Field(
        default="", description="GitHub App Private Key"
    )
    GITHUB_WEBHOOK_SECRET: str = Field(
        default="", description="GitHub Webhook HMAC Secret"
    )

    # Repository Scanner & Workspaces
    SCAN_WORKSPACE_BASE_DIR: str = Field(
        default="/tmp/scans", description="Root temporary workspace directory for repository cloning"
    )
    SCAN_MAX_REPO_SIZE_MB: int = Field(
        default=500, description="Maximum allowed repository size in MB"
    )
    SCAN_MAX_FILE_COUNT: int = Field(
        default=10000, description="Maximum allowed total file count per repository scan"
    )
    SCAN_MAX_FILE_SIZE_BYTES: int = Field(
        default=1048576, description="Maximum allowed single file size in bytes (1MB)"
    )
    SCAN_GIT_TIMEOUT_SECONDS: int = Field(
        default=120, description="Subprocess timeout in seconds for git operations"
    )
    SCAN_IGNORE_PATTERNS_FILE: str = Field(
        default="config/scan_ignore_patterns.yaml",
        description="Path to scan ignore patterns config YAML file",
    )

    # Persistence & Queue
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/code_review_platform",
        description="Async PostgreSQL connection URL",
    )
    DB_POOL_SIZE: int = Field(default=20, description="SQLAlchemy DB connection pool size")
    DB_MAX_OVERFLOW: int = Field(
        default=10, description="SQLAlchemy DB connection max overflow"
    )
    DB_POOL_TIMEOUT: int = Field(
        default=30, description="SQLAlchemy pool timeout in seconds"
    )
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0", description="Redis connection URL"
    )

    # CORS & Health
    CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins",
    )
    HEALTH_CHECK_TIMEOUT_SECONDS: float = Field(
        default=2.0, description="Health check per-dependency timeout in seconds"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: Any) -> Any:
        """Parses comma-separated string into a list of origins if necessary."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url_driver(cls, v: str) -> str:
        """Ensures DATABASE_URL uses the asyncpg driver."""
        if v.startswith("postgresql://"):
            return v.replace("postgresql://", "postgresql+asyncpg://", 1)
        if not v.startswith("postgresql+asyncpg://") and not v.startswith("sqlite+aiosqlite://"):
            raise ConfigError(
                "DATABASE_URL must use asyncpg driver ('postgresql+asyncpg://...')"
            )
        return v

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str, info: Any) -> str:
        """Validates secret key length and ensures production environment safety."""
        env = info.data.get("ENVIRONMENT", "development")
        if env in ("production", "staging") and (
            v == "change-me-to-a-secure-random-secret-key-32-chars-min"
            or len(v) < 32
        ):
            raise ConfigError(
                "In production or staging, SECRET_KEY must be a secure random key at least 32 characters long."
            )
        return v


@lru_cache
def get_settings() -> Settings:
    """Returns a cached Settings instance for FastAPI dependency injection."""
    return Settings()
