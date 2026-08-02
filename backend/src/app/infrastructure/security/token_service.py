"""Cryptographic TokenService providing JWT access token signing/validation and SHA-256 refresh hashing."""

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict
import jwt

from app.infrastructure.config.settings import Settings, get_settings


class TokenError(ValueError):
    """Exception raised for invalid or expired tokens."""

    pass


class TokenService:
    """Encapsulates cryptographic JWT issuance/verification and SHA-256 refresh token operations."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def create_access_token(
        self, user_id: uuid.UUID, github_user_id: int, username: str
    ) -> str:
        """Issues a short-lived JWT access token containing standard claims."""
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=self._settings.ACCESS_TOKEN_EXPIRE_MINUTES)

        payload: Dict[str, Any] = {
            "sub": str(user_id),
            "github_user_id": github_user_id,
            "username": username,
            "iat": int(now.timestamp()),
            "exp": int(expires_at.timestamp()),
            "jti": str(uuid.uuid4()),
            "type": "access",
        }

        return jwt.encode(
            payload,
            self._settings.SECRET_KEY,
            algorithm=self._settings.JWT_ALGORITHM,
        )

    def decode_access_token(self, token: str) -> Dict[str, Any]:
        """Decodes and validates a JWT access token."""
        try:
            payload = jwt.decode(
                token,
                self._settings.SECRET_KEY,
                algorithms=[self._settings.JWT_ALGORITHM],
            )
            if payload.get("type") != "access":
                raise TokenError("Invalid token type")
            return payload
        except jwt.ExpiredSignatureError:
            raise TokenError("Access token has expired")
        except jwt.InvalidTokenError as e:
            raise TokenError(f"Invalid access token: {str(e)}")

    def generate_raw_refresh_token(self) -> str:
        """Generates a cryptographically secure 64-character hex refresh token."""
        return secrets.token_hex(32)

    def hash_refresh_token(self, raw_token: str) -> str:
        """Computes SHA-256 hash of a raw refresh token."""
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
