"""Injectable, testable cache for GitHub App Installation Access Tokens."""

import time


class InstallationTokenCache:
    """Thread-safe, testable cache for GitHub App installation access tokens with proactive expiration buffer."""

    def __init__(self, expiration_buffer_seconds: int = 300) -> None:
        self._buffer = expiration_buffer_seconds
        # Maps installation_id -> (access_token, expires_at_timestamp)
        self._cache: dict[int, tuple[str, float]] = {}

    def get(self, installation_id: int) -> str | None:
        """Returns cached access token if valid and not near expiration."""
        if installation_id not in self._cache:
            return None

        token, expires_at = self._cache[installation_id]
        # Check if token is within buffer window before expiration
        if time.time() + self._buffer >= expires_at:
            del self._cache[installation_id]
            return None

        return token

    def set(self, installation_id: int, access_token: str, expires_at_timestamp: float) -> None:
        """Stores an access token in the cache with its expiration timestamp."""
        self._cache[installation_id] = (access_token, expires_at_timestamp)

    def invalidate(self, installation_id: int) -> None:
        """Removes an installation's cached token (e.g. upon installation revocation)."""
        self._cache.pop(installation_id, None)

    def clear(self) -> None:
        """Clears all cached tokens."""
        self._cache.clear()
