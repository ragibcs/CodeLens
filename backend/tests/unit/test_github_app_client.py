"""Unit tests for GitHubAppClient and ScmProviderPort adapter."""

import httpx
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.domain.ports.scm_provider import (
    InstallationRevokedError,
    RateLimitedError,
    ScmInlineComment,
)
from app.infrastructure.config.settings import Settings
from app.infrastructure.external.github.github_app_client import GitHubAppClient
from app.infrastructure.external.github.token_cache import InstallationTokenCache


@pytest.fixture
def rsa_private_key_pem() -> str:
    """Generates a transient RSA private key for testing App JWT generation."""
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return pem.decode("utf-8")


@pytest.fixture
def mock_settings(rsa_private_key_pem: str) -> Settings:
    return Settings(
        _env_file=None,
        GITHUB_APP_ID=123456,
        GITHUB_APP_PRIVATE_KEY=rsa_private_key_pem,
        GITHUB_WEBHOOK_SECRET="test_secret",
    )


@pytest.mark.anyio
async def test_generate_app_jwt(mock_settings: Settings) -> None:
    client = GitHubAppClient(settings=mock_settings)
    jwt_token = client._generate_app_jwt()
    assert jwt_token is not None
    assert isinstance(jwt_token, str)


@pytest.mark.anyio
async def test_get_installation_access_token_success(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/access_tokens"):
            return httpx.Response(
                201,
                json={
                    "token": "ghs_mock_installation_token_123",
                    "expires_at": "2030-01-01T00:00:00Z",
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        token = await app_client.get_installation_access_token(999)
        assert token == "ghs_mock_installation_token_123"
        # Verify cached
        assert token_cache.get(999) == "ghs_mock_installation_token_123"


@pytest.mark.anyio
async def test_get_installation_access_token_revoked(mock_settings: Settings) -> None:
    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"message": "Not Found"})

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(settings=mock_settings, http_client=http_client)
        with pytest.raises(InstallationRevokedError):
            await app_client.get_installation_access_token(999)


@pytest.mark.anyio
async def test_get_installation_access_token_rate_limited(mock_settings: Settings) -> None:
    async def mock_handler(request: httpx.Request) -> httpx.Response:
        headers = {"X-RateLimit-Remaining": "0", "Retry-After": "120"}
        return httpx.Response(403, headers=headers, json={"message": "Rate limit exceeded"})

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(settings=mock_settings, http_client=http_client)
        with pytest.raises(RateLimitedError) as exc_info:
            await app_client.get_installation_access_token(999)
        assert exc_info.value.retry_after_seconds == 120


@pytest.mark.anyio
async def test_get_repository(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()
    token_cache.set(999, "cached_token", 4102444800.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/repos/acme/widgets":
            return httpx.Response(
                200,
                json={
                    "id": 8888,
                    "name": "widgets",
                    "full_name": "acme/widgets",
                    "default_branch": "main",
                    "private": True,
                },
            )
        return httpx.Response(404)

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        repo = await app_client.get_repository(999, "acme", "widgets")
        assert repo.github_repo_id == 8888
        assert repo.full_name == "acme/widgets"
        assert repo.default_branch == "main"
        assert repo.is_private is True


@pytest.mark.anyio
async def test_get_pull_request_diff(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()
    token_cache.set(999, "cached_token", 4102444800.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="--- a/file.py\n+++ b/file.py\n@@ -1 +1 @@\n-old\n+new")

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        diff = await app_client.get_pull_request_diff(999, "acme", "widgets", 42)
        assert "--- a/file.py" in diff


@pytest.mark.anyio
async def test_list_changed_files(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()
    token_cache.set(999, "cached_token", 4102444800.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json=[
                {
                    "filename": "src/main.py",
                    "status": "modified",
                    "additions": 10,
                    "deletions": 2,
                    "changes": 12,
                }
            ],
        )

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        files = await app_client.list_changed_files(999, "acme", "widgets", 42)
        assert len(files) == 1
        assert files[0].filename == "src/main.py"
        assert files[0].additions == 10


@pytest.mark.anyio
async def test_post_review_comment(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()
    token_cache.set(999, "cached_token", 4102444800.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"id": 101, "state": "COMMENTED"})

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        res = await app_client.post_review_comment(
            999,
            "acme",
            "widgets",
            42,
            "sha123",
            "LGTM overall",
            [ScmInlineComment(path="main.py", line=10, body="Consider refactoring.")],
        )
        assert res["id"] == 101


@pytest.mark.anyio
async def test_check_run_lifecycle(mock_settings: Settings) -> None:
    token_cache = InstallationTokenCache()
    token_cache.set(999, "cached_token", 4102444800.0)

    async def mock_handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            return httpx.Response(201, json={"id": 777})
        elif request.method == "PATCH":
            return httpx.Response(200, json={"id": 777, "status": "completed"})
        return httpx.Response(400)

    transport = httpx.MockTransport(mock_handler)
    async with httpx.AsyncClient(transport=transport) as http_client:
        app_client = GitHubAppClient(
            settings=mock_settings,
            token_cache=token_cache,
            http_client=http_client,
        )

        check_id = await app_client.create_check_run(
            999, "acme", "widgets", "CodeLens AI", "sha123", "Scanning diff"
        )
        assert check_id == 777

        await app_client.update_check_run(
            999,
            "acme",
            "widgets",
            777,
            status="completed",
            conclusion="success",
            title="CodeLens AI Review Passed",
            summary="0 issues detected",
        )
