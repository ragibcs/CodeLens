"""Unit tests for InstallationTokenCache."""

import time

from app.infrastructure.external.github.token_cache import InstallationTokenCache


def test_token_cache_hit_and_miss() -> None:
    cache = InstallationTokenCache(expiration_buffer_seconds=300)
    assert cache.get(12345) is None

    # Set valid token expiring in 1 hour
    now = time.time()
    cache.set(12345, "token_abc123", now + 3600)
    assert cache.get(12345) == "token_abc123"


def test_token_cache_expiration_buffer() -> None:
    cache = InstallationTokenCache(expiration_buffer_seconds=300)
    now = time.time()

    # Token expiring in 200 seconds is within the 300 second buffer window -> should return None
    cache.set(12345, "near_expired_token", now + 200)
    assert cache.get(12345) is None


def test_token_cache_invalidation() -> None:
    cache = InstallationTokenCache()
    now = time.time()
    cache.set(12345, "token_1", now + 3600)
    cache.set(67890, "token_2", now + 3600)

    cache.invalidate(12345)
    assert cache.get(12345) is None
    assert cache.get(67890) == "token_2"

    cache.clear()
    assert cache.get(67890) is None
