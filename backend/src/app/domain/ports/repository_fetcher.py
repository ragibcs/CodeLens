"""Domain port interface for isolated Git repository fetching and workspace management."""

import uuid
from pathlib import Path
from typing import Protocol

from app.domain.entities.scan_target import DiffHunk


class ScannerError(Exception):
    """Base domain exception for repository scanner operations."""

    pass


class RepositoryFetchError(ScannerError):
    """Raised when git clone/fetch operation fails or times out."""

    pass


class RepositoryTooLargeError(ScannerError):
    """Raised when target repository or file count exceeds guardrail limits."""

    def __init__(self, message: str, measured_val: int, limit_val: int) -> None:
        super().__init__(message)
        self.measured_val = measured_val
        self.limit_val = limit_val


class StaleReferenceError(ScannerError):
    """Raised when specified commit SHA or reference cannot be resolved (e.g. force push)."""

    pass


class RepositoryFetcherPort(Protocol):
    """Domain port isolating workspace creation, git operations, and file retrieval."""

    async def clone_or_update(
        self,
        installation_token: str,
        clone_url: str,
        commit_sha: str,
        job_id: uuid.UUID,
        base_sha: str | None = None,
    ) -> Path:
        """Shallow-clones or updates repository into an isolated workspace directory (/tmp/scans/{job_id}/)."""
        ...

    async def get_changed_files(
        self,
        workspace_path: Path,
        base_sha: str,
        head_sha: str,
    ) -> tuple[list[str], dict[str, list[DiffHunk]]]:
        """Calculates changed file paths and parses diff hunks between base_sha and head_sha."""
        ...

    async def list_all_files(
        self,
        workspace_path: Path,
    ) -> list[str]:
        """Lists all tracked non-binary, non-ignored files in the workspace."""
        ...

    async def read_file(
        self,
        workspace_path: Path,
        relative_path: str,
        max_bytes: int = 1_000_000,
    ) -> str:
        """Reads file content safely with size validation."""
        ...

    async def cleanup_workspace(
        self,
        workspace_path: Path,
    ) -> None:
        """Safely and securely removes the per-job temporary workspace directory."""
        ...
