"""Abstract Domain Port interface for Source Code Management (SCM) providers."""

from dataclasses import dataclass
from typing import Any, Protocol


class RateLimitedError(ValueError):
    """Exception raised when SCM API rate limit is exceeded."""

    def __init__(self, message: str, retry_after_seconds: int = 60) -> None:
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class InstallationRevokedError(ValueError):
    """Exception raised when GitHub App installation is uninstalled/revoked."""

    pass


@dataclass(frozen=True)
class ScmRepositoryDetails:
    """Repository metadata returned by SCM provider."""

    github_repo_id: int
    name: str
    full_name: str
    default_branch: str
    is_private: bool


@dataclass(frozen=True)
class ScmFileChange:
    """Represents a modified, added, or deleted file in a PR/commit."""

    filename: str
    status: str  # modified, added, deleted, renamed
    additions: int
    deletions: int
    changes: int
    raw_content: str | None = None


@dataclass(frozen=True)
class ScmInlineComment:
    """Inline review comment on a specific line of a file."""

    path: str
    line: int
    body: str


class ScmProviderPort(Protocol):
    """Abstract interface port for SCM providers (GitHub, GitLab, Bitbucket)."""

    async def get_repository(self, installation_id: int, owner: str, repo: str) -> ScmRepositoryDetails:
        """Fetches repository metadata from SCM provider."""
        ...

    async def get_pull_request_diff(self, installation_id: int, owner: str, repo: str, pr_number: int) -> str:
        """Fetches raw unified git diff for a pull request."""
        ...

    async def list_changed_files(self, installation_id: int, owner: str, repo: str, pr_number: int) -> list[ScmFileChange]:
        """Lists changed files with modification stats in a pull request."""
        ...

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
        """Posts a batched PR code review with inline file/line comments."""
        ...

    async def create_check_run(
        self,
        installation_id: int,
        owner: str,
        repo: str,
        name: str,
        head_sha: str,
        summary: str,
    ) -> int:
        """Creates a Check Run on GitHub commit and returns check_run_id."""
        ...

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
        """Updates an existing Check Run with progress or final results."""
        ...
