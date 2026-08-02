"""Abstract Domain Port interface for OAuth 2.0 authentication providers."""

from dataclasses import dataclass
from typing import Optional, Protocol


@dataclass(frozen=True)
class OAuthUserProfile:
    """Standardized user profile attributes returned by OAuth provider."""

    github_user_id: int
    username: str
    email: Optional[str]
    avatar_url: Optional[str]


class OAuthProviderPort(Protocol):
    """Abstract interface port for OAuth 2.0 providers (e.g., GitHub, GitLab, Bitbucket)."""

    def get_authorization_url(self, state: str) -> str:
        """Constructs the provider OAuth authorization URL with state parameter."""
        ...

    async def exchange_code_for_user_profile(self, code: str) -> OAuthUserProfile:
        """Exchanges authorization code for an access token and fetches user profile."""
        ...
