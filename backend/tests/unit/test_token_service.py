"""Unit tests for cryptographic TokenService (JWT signing, decoding, refresh hashing)."""

import uuid
from datetime import timedelta
import pytest
from app.infrastructure.config.settings import Settings
from app.infrastructure.security.token_service import TokenError, TokenService


@pytest.fixture
def token_service() -> TokenService:
    """Provides a configured TokenService instance for unit testing."""
    settings = Settings(
        SECRET_KEY="test-secret-key-that-is-at-least-32-chars-long-12345",
        ACCESS_TOKEN_EXPIRE_MINUTES=5,
    )
    return TokenService(settings)


def test_create_and_decode_access_token(token_service: TokenService) -> None:
    """Verifies access token creation and successful decoding of standard claims."""
    user_id = uuid.uuid4()
    github_user_id = 998877
    username = "jrivera"

    token = token_service.create_access_token(
        user_id=user_id,
        github_user_id=github_user_id,
        username=username,
    )

    assert isinstance(token, str)
    payload = token_service.decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["github_user_id"] == github_user_id
    assert payload["username"] == username
    assert payload["type"] == "access"


def test_decode_invalid_access_token(token_service: TokenService) -> None:
    """Verifies that an invalid JWT raises TokenError."""
    with pytest.raises(TokenError, match="Invalid access token"):
        token_service.decode_access_token("invalid.jwt.token")


def test_generate_and_hash_refresh_token(token_service: TokenService) -> None:
    """Verifies raw refresh token generation and deterministic SHA-256 hashing."""
    raw_token = token_service.generate_raw_refresh_token()
    assert len(raw_token) == 64  # 32 bytes hex encoded

    hash1 = token_service.hash_refresh_token(raw_token)
    hash2 = token_service.hash_refresh_token(raw_token)

    assert len(hash1) == 64  # SHA-256 hex length
    assert hash1 == hash2  # Deterministic hashing
