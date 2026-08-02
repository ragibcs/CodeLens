"""GitHub App Client implementing ScmProviderPort using RS256 App JWTs and cached Installation Tokens."""

import time
from datetime import datetime
from typing import Any, cast

import httpx
import jwt
import structlog

from app.domain.ports.scm_provider import (
    InstallationRevokedError,
    RateLimitedError,
    ScmFileChange,
    ScmInlineComment,
    ScmProviderPort,
    ScmRepositoryDetails,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.external.github.token_cache import InstallationTokenCache

logger = structlog.get_logger("infrastructure.github_app")


class GitHubAppClient(ScmProviderPort):
    """Adapter for GitHub App API interactions implementing ScmProviderPort."""

    def __init__(
        self,
        settings: Settings | None = None,
        token_cache: InstallationTokenCache | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        self._token_cache = token_cache or InstallationTokenCache()
        self._http_client = http_client

    def _generate_app_jwt(self) -> str:
        """Generates a short-lived RS256 JWT signed with the GitHub App's private key."""
        now = int(time.time())
        payload = {
            "iat": now - 60,
            "exp": now + (10 * 60),  # Max 10 minutes lifetime allowed by GitHub
            "iss": str(self._settings.GITHUB_APP_ID),
        }

        private_key = self._settings.GITHUB_APP_PRIVATE_KEY
        if "\\n" in private_key:
            private_key = private_key.replace("\\n", "\n")

        return jwt.encode(payload, private_key, algorithm="RS256")

    async def get_installation_access_token(self, installation_id: int) -> str:
        """Fetches or returns cached Installation Access Token for a target installation_id."""
        cached_token = self._token_cache.get(installation_id)
        if cached_token:
            return cached_token

        app_jwt = self._generate_app_jwt()
        url = f"https://api.github.com/app/installations/{installation_id}/access_tokens"
        headers = {
            "Authorization": f"Bearer {app_jwt}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }

        async def _request(client: httpx.AsyncClient) -> str:
            resp = await client.post(url, headers=headers)
            if resp.status_code == 404:
                logger.error("GitHub App installation uninstalled or revoked", installation_id=installation_id)
                raise InstallationRevokedError(f"Installation ID {installation_id} was revoked or not found.")
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)

            if resp.status_code != 201:
                logger.error("Failed to request installation access token", status_code=resp.status_code)
                raise ValueError(f"GitHub installation token request failed with status {resp.status_code}")

            data = resp.json()
            token = str(data["token"])
            expires_at_str = str(data["expires_at"])
            # Parse ISO 8601 timestamp to epoch seconds
            expires_at_dt = datetime.fromisoformat(expires_at_str.replace("Z", "+00:00"))
            expires_at_ts = expires_at_dt.timestamp()

            self._token_cache.set(installation_id, token, expires_at_ts)
            return token

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    def _handle_rate_limit_response(self, response: httpx.Response) -> None:
        """Parses GitHub rate limit headers and raises RateLimitedError."""
        remaining = response.headers.get("X-RateLimit-Remaining")
        retry_after = response.headers.get("Retry-After") or "60"
        if remaining == "0" or response.status_code == 403:
            raise RateLimitedError("GitHub API rate limit exceeded.", retry_after_seconds=int(retry_after))

    async def get_repository(self, installation_id: int, owner: str, repo: str) -> ScmRepositoryDetails:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }

        async def _request(client: httpx.AsyncClient) -> ScmRepositoryDetails:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code == 404:
                raise ValueError(f"Repository {owner}/{repo} not found.")

            data = resp.json()
            return ScmRepositoryDetails(
                github_repo_id=data["id"],
                name=data["name"],
                full_name=data["full_name"],
                default_branch=data.get("default_branch", "main"),
                is_private=data.get("private", True),
            )

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    async def get_pull_request_diff(self, installation_id: int, owner: str, repo: str, pr_number: int) -> str:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3.diff",
            "User-Agent": "CodeLens-App",
        }

        async def _request(client: httpx.AsyncClient) -> str:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code != 200:
                raise ValueError(f"Failed to fetch PR diff: HTTP {resp.status_code}")
            return resp.text

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    async def list_changed_files(self, installation_id: int, owner: str, repo: str, pr_number: int) -> list[ScmFileChange]:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files?per_page=100"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }

        async def _request(client: httpx.AsyncClient) -> list[ScmFileChange]:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code != 200:
                raise ValueError(f"Failed to list PR changed files: HTTP {resp.status_code}")

            items = resp.json()
            return [
                ScmFileChange(
                    filename=item["filename"],
                    status=item["status"],
                    additions=item["additions"],
                    deletions=item["deletions"],
                    changes=item["changes"],
                )
                for item in items
            ]

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    async def post_review_comment(
        self,
        installation_id: int,
        owner: str,
        repo: str,
        pr_number: int,
        commit_sha: str,
        body: str,
        comments: list[ScmInlineComment],
        event: str = "COMMENT",
    ) -> dict[str, Any]:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/reviews"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }

        formatted_comments = [
            {"path": c.path, "line": c.line, "body": c.body} for c in comments
        ]

        payload = {
            "commit_id": commit_sha,
            "body": body,
            "event": event,
            "comments": formatted_comments,
        }

        async def _request(client: httpx.AsyncClient) -> dict[str, Any]:
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code not in (200, 201):
                raise ValueError(f"Failed to post PR review comment: HTTP {resp.status_code}")
            return cast(dict[str, Any], resp.json())

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    async def create_check_run(
        self,
        installation_id: int,
        owner: str,
        repo: str,
        name: str,
        head_sha: str,
        summary: str,
    ) -> int:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}/check-runs"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }
        payload = {
            "name": name,
            "head_sha": head_sha,
            "status": "in_progress",
            "output": {"title": name, "summary": summary},
        }

        async def _request(client: httpx.AsyncClient) -> int:
            resp = await client.post(url, json=payload, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code not in (200, 201):
                raise ValueError(f"Failed to create check run: HTTP {resp.status_code}")
            return int(resp.json()["id"])

        if self._http_client:
            return await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _request(client)

    async def update_check_run(
        self,
        installation_id: int,
        owner: str,
        repo: str,
        check_run_id: int,
        status: str,
        conclusion: str | None,
        title: str,
        summary: str,
        text: str | None = None,
    ) -> None:
        token = await self.get_installation_access_token(installation_id)
        url = f"https://api.github.com/repos/{owner}/{repo}/check-runs/{check_run_id}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "CodeLens-App",
        }
        payload: dict[str, Any] = {
            "status": status,
            "output": {"title": title, "summary": summary},
        }
        if conclusion:
            payload["conclusion"] = conclusion
        if text:
            payload["output"]["text"] = text

        async def _request(client: httpx.AsyncClient) -> None:
            resp = await client.patch(url, json=payload, headers=headers)
            if resp.status_code == 403:
                self._handle_rate_limit_response(resp)
            if resp.status_code != 200:
                raise ValueError(f"Failed to update check run: HTTP {resp.status_code}")

        if self._http_client:
            await _request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                await _request(client)
