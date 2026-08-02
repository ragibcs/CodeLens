"""GitHub OAuth2 Client Adapter implementing OAuthProviderPort."""

import urllib.parse

import httpx
import structlog

from app.domain.ports.oauth_provider import OAuthProviderPort, OAuthUserProfile
from app.infrastructure.config.settings import Settings, get_settings

logger = structlog.get_logger("infrastructure.github_oauth")


class GitHubOAuthError(ValueError):
    """Exception raised when GitHub OAuth authorization or API calls fail."""

    pass


class GitHubOAuthClient(OAuthProviderPort):
    """Adapter for GitHub OAuth2 Authorization Code flow and User Profile API."""

    def __init__(self, settings: Settings | None = None, http_client: httpx.AsyncClient | None = None) -> None:
        self._settings = settings or get_settings()
        self._http_client = http_client

    def get_authorization_url(self, state: str) -> str:
        """Constructs the GitHub OAuth authorization URL with requested permission scopes."""
        params = {
            "client_id": self._settings.GITHUB_CLIENT_ID,
            "redirect_uri": self._settings.GITHUB_OAUTH_REDIRECT_URI,
            "scope": "read:user user:email",
            "state": state,
        }
        return f"https://github.com/login/oauth/authorize?{urllib.parse.urlencode(params)}"

    async def exchange_code_for_user_profile(self, code: str) -> OAuthUserProfile:
        """Exchanges authorization code for GitHub access token and fetches user profile."""
        token_url = "https://github.com/login/oauth/access_token"
        headers = {"Accept": "application/json"}
        payload = {
            "client_id": self._settings.GITHUB_CLIENT_ID,
            "client_secret": self._settings.GITHUB_CLIENT_SECRET,
            "code": code,
            "redirect_uri": self._settings.GITHUB_OAUTH_REDIRECT_URI,
        }

        async def _make_request(client: httpx.AsyncClient) -> OAuthUserProfile:
            token_resp = await client.post(token_url, json=payload, headers=headers)
            if token_resp.status_code != 200:
                logger.error("GitHub OAuth token exchange failed", status_code=token_resp.status_code)
                raise GitHubOAuthError("Failed to exchange OAuth code with GitHub")

            token_data = token_resp.json()
            access_token = token_data.get("access_token")
            if not access_token:
                error_desc = token_data.get("error_description", "Unknown error")
                logger.error("GitHub OAuth response missing access token", error=error_desc)
                raise GitHubOAuthError(f"GitHub OAuth error: {error_desc}")

            # Fetch User Profile
            user_url = "https://api.github.com/user"
            auth_headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "CodeLens-App",
            }
            user_resp = await client.get(user_url, headers=auth_headers)
            if user_resp.status_code != 200:
                logger.error("GitHub API user profile request failed", status_code=user_resp.status_code)
                raise GitHubOAuthError("Failed to fetch user profile from GitHub API")

            user_data = user_resp.json()
            email = user_data.get("email")

            # Fallback to fetch primary email if private
            if not email:
                emails_resp = await client.get("https://api.github.com/user/emails", headers=auth_headers)
                if emails_resp.status_code == 200:
                    emails_data = emails_resp.json()
                    for e in emails_data:
                        if e.get("primary") and e.get("verified"):
                            email = e.get("email")
                            break

            return OAuthUserProfile(
                github_user_id=user_data["id"],
                username=user_data["login"],
                email=email,
                avatar_url=user_data.get("avatar_url"),
            )

        if self._http_client:
            return await _make_request(self._http_client)
        else:
            async with httpx.AsyncClient() as client:
                return await _make_request(client)
