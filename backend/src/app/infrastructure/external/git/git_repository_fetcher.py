"""Adapter implementation of RepositoryFetcherPort for Git operations over HTTPS."""

import asyncio
import re
import shutil
import uuid
from pathlib import Path

import structlog

from app.domain.entities.scan_target import DiffHunk
from app.domain.ports.repository_fetcher import (
    RepositoryFetcherPort,
    RepositoryFetchError,
    RepositoryTooLargeError,
    StaleReferenceError,
)
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.scanning.ignore_patterns import IgnorePatternMatcher

logger = structlog.get_logger("infrastructure.git_fetcher")


class GitRepositoryFetcher(RepositoryFetcherPort):
    """Git adapter performing shallow clones, diff parsing, and workspace security enforcement."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    def _redact_credentials(self, text: str, token: str) -> str:
        """Redacts token or credentials from string text/logs."""
        if not text:
            return ""
        if token and token in text:
            text = text.replace(token, "[REDACTED_TOKEN]")
        # Generic URL credential regex replacement
        return re.sub(r"x-access-token:[^@]+@", "x-access-token:[REDACTED_TOKEN]@", text)

    async def _run_subprocess(
        self, cmd: list[str], cwd: Path | None = None, token_for_redaction: str = ""
    ) -> tuple[int, str, str]:
        """Executes a subprocess command with timeout and credential redaction."""
        try:
            async with asyncio.timeout(self._settings.SCAN_GIT_TIMEOUT_SECONDS):
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=cwd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout_b, stderr_b = await proc.communicate()
                stdout = stdout_b.decode("utf-8", errors="replace")
                stderr = stderr_b.decode("utf-8", errors="replace")
                return proc.returncode or 0, stdout, stderr
        except TimeoutError:
            clean_cmd = " ".join([self._redact_credentials(c, token_for_redaction) for c in cmd])
            logger.error("Git subprocess timed out", command=clean_cmd, timeout=self._settings.SCAN_GIT_TIMEOUT_SECONDS)
            raise RepositoryFetchError(f"Git command timed out after {self._settings.SCAN_GIT_TIMEOUT_SECONDS}s: {clean_cmd}")
        except Exception as e:
            clean_err = self._redact_credentials(str(e), token_for_redaction)
            raise RepositoryFetchError(f"Subprocess execution error: {clean_err}")

    async def clone_or_update(
        self,
        installation_token: str,
        clone_url: str,
        commit_sha: str,
        job_id: uuid.UUID,
        base_sha: str | None = None,
    ) -> Path:
        """Shallow-clones repository into isolated workspace `/tmp/scans/{job_id}/`."""
        base_dir = Path(self._settings.SCAN_WORKSPACE_BASE_DIR)
        base_dir.mkdir(parents=True, exist_ok=True)

        workspace_path = base_dir / str(job_id)
        if workspace_path.exists():
            shutil.rmtree(workspace_path, ignore_errors=True)

        workspace_path.mkdir(mode=0o700, parents=True, exist_ok=True)

        # Build authenticated HTTPS clone URL
        auth_url = clone_url
        if installation_token and "github.com" in clone_url:
            auth_url = clone_url.replace(
                "https://", f"https://x-access-token:{installation_token}@"
            )

        logger.info(
            "Cloning repository into isolated workspace",
            job_id=str(job_id),
            commit_sha=commit_sha,
            workspace=str(workspace_path),
        )

        # 1. Shallow clone default branch tip
        code, stdout, stderr = await self._run_subprocess(
            ["git", "clone", "--depth=1", "--no-single-branch", auth_url, str(workspace_path)],
            token_for_redaction=installation_token,
        )
        if code != 0:
            clean_err = self._redact_credentials(stderr, installation_token)
            logger.error("Failed to clone repository", error=clean_err, job_id=str(job_id))
            await self.cleanup_workspace(workspace_path)
            raise RepositoryFetchError(f"Failed to clone repository: {clean_err}")

        # 2. Fetch specific commit_sha if missing
        code, _, _ = await self._run_subprocess(
            ["git", "checkout", commit_sha],
            cwd=workspace_path,
            token_for_redaction=installation_token,
        )
        if code != 0:
            # Deepen fetch to locate target commit
            fetch_depth = "100"
            await self._run_subprocess(
                ["git", "fetch", f"--depth={fetch_depth}", "origin", commit_sha],
                cwd=workspace_path,
                token_for_redaction=installation_token,
            )
            code, _, stderr = await self._run_subprocess(
                ["git", "checkout", commit_sha],
                cwd=workspace_path,
                token_for_redaction=installation_token,
            )
            if code != 0:
                clean_err = self._redact_credentials(stderr, installation_token)
                await self.cleanup_workspace(workspace_path)
                raise StaleReferenceError(
                    f"Commit SHA {commit_sha} not found in repository (stale reference or force-pushed): {clean_err}"
                )

        # 3. Check for submodules notice
        if (workspace_path / ".gitmodules").exists():
            logger.info(
                "Git submodules detected in repository; skipping submodules for v1",
                job_id=str(job_id),
            )

        # 4. Measure workspace size guardrail
        total_size_bytes = sum(
            f.stat().st_size for f in workspace_path.glob("**/*") if f.is_file()
        )
        total_size_mb = total_size_bytes / (1024 * 1024)
        if total_size_mb > self._settings.SCAN_MAX_REPO_SIZE_MB:
            logger.error(
                "Repository exceeds max size limit",
                size_mb=total_size_mb,
                limit_mb=self._settings.SCAN_MAX_REPO_SIZE_MB,
            )
            await self.cleanup_workspace(workspace_path)
            raise RepositoryTooLargeError(
                f"Repository size {total_size_mb:.1f}MB exceeds limit of {self._settings.SCAN_MAX_REPO_SIZE_MB}MB",
                measured_val=int(total_size_mb),
                limit_val=self._settings.SCAN_MAX_REPO_SIZE_MB,
            )

        return workspace_path

    async def get_changed_files(
        self,
        workspace_path: Path,
        base_sha: str,
        head_sha: str,
    ) -> tuple[list[str], dict[str, list[DiffHunk]]]:
        """Parses changed file names and diff hunks between base_sha and head_sha."""
        # 1. Fetch base_sha if not present locally
        code, _, _ = await self._run_subprocess(
            ["git", "rev-parse", "--verify", base_sha], cwd=workspace_path
        )
        if code != 0:
            await self._run_subprocess(
                ["git", "fetch", "--depth=100", "origin", base_sha], cwd=workspace_path
            )

        # 2. Get name-status list
        code, stdout, stderr = await self._run_subprocess(
            ["git", "diff", "--name-status", f"{base_sha}...{head_sha}"],
            cwd=workspace_path,
        )
        if code != 0:
            # Fallback to direct comparison if merge-base fail
            code, stdout, stderr = await self._run_subprocess(
                ["git", "diff", "--name-status", base_sha, head_sha],
                cwd=workspace_path,
            )
            if code != 0:
                raise RepositoryFetchError(f"Failed to diff references {base_sha} and {head_sha}: {stderr}")

        changed_files: list[str] = []
        for line in stdout.splitlines():
            parts = line.strip().split(maxsplit=1)
            if len(parts) == 2:
                status, file_path = parts[0], parts[1]
                # Filter out deleted files (D)
                if not status.startswith("D"):
                    changed_files.append(file_path)

        # 3. Get raw diff for hunk parsing
        code, diff_output, _ = await self._run_subprocess(
            ["git", "diff", "-U3", f"{base_sha}...{head_sha}"],
            cwd=workspace_path,
        )
        if code != 0:
            code, diff_output, _ = await self._run_subprocess(
                ["git", "diff", "-U3", base_sha, head_sha],
                cwd=workspace_path,
            )

        hunks_by_file = self._parse_unified_diff(diff_output)
        return changed_files, hunks_by_file

    def _parse_unified_diff(self, diff_text: str) -> dict[str, list[DiffHunk]]:
        """Parses unified git diff output into structured DiffHunks grouped by file path."""
        hunks_map: dict[str, list[DiffHunk]] = {}
        current_file: str | None = None
        current_hunk_lines: list[str] = []
        current_hunk_header: str | None = None
        old_start = old_lines = new_start = new_lines = 0

        hunk_header_re = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)")

        def flush_hunk() -> None:
            nonlocal current_hunk_header, current_file, old_start, old_lines, new_start, new_lines
            if current_file and current_hunk_header:
                if current_file not in hunks_map:
                    hunks_map[current_file] = []
                hunks_map[current_file].append(
                    DiffHunk(
                        old_start=old_start,
                        old_lines=old_lines,
                        new_start=new_start,
                        new_lines=new_lines,
                        header=current_hunk_header,
                        lines=list(current_hunk_lines),
                    )
                )
                current_hunk_lines.clear()
                current_hunk_header = None

        for line in diff_text.splitlines():
            if line.startswith("diff --git "):
                flush_hunk()
                current_file = None
            elif line.startswith("+++ b/"):
                flush_hunk()
                current_file = line[6:]
                if current_file not in hunks_map:
                    hunks_map[current_file] = []
            elif line.startswith("@@ ") and current_file:
                flush_hunk()
                match = hunk_header_re.match(line)
                if match:
                    old_start = int(match.group(1))
                    old_lines = int(match.group(2)) if match.group(2) is not None else 1
                    new_start = int(match.group(3))
                    new_lines = int(match.group(4)) if match.group(4) is not None else 1
                    current_hunk_header = line
            elif current_hunk_header is not None and current_file is not None:
                current_hunk_lines.append(line)

        flush_hunk()
        return hunks_map

    async def list_all_files(self, workspace_path: Path) -> list[str]:
        """Lists all tracked non-ignored files in workspace using `git ls-files`."""
        code, stdout, stderr = await self._run_subprocess(
            ["git", "ls-files"], cwd=workspace_path
        )
        if code != 0:
            raise RepositoryFetchError(f"Failed to list workspace files: {stderr}")

        ignore_yaml_path = Path(self._settings.SCAN_IGNORE_PATTERNS_FILE)
        matcher = IgnorePatternMatcher.from_yaml_file(ignore_yaml_path)

        all_files: list[str] = []
        for line in stdout.splitlines():
            rel_path = line.strip()
            if rel_path and not matcher.is_ignored(rel_path):
                all_files.append(rel_path)

        if len(all_files) > self._settings.SCAN_MAX_FILE_COUNT:
            raise RepositoryTooLargeError(
                f"Repository contains {len(all_files)} files, exceeding limit of {self._settings.SCAN_MAX_FILE_COUNT}",
                measured_val=len(all_files),
                limit_val=self._settings.SCAN_MAX_FILE_COUNT,
            )

        return all_files

    async def read_file(
        self,
        workspace_path: Path,
        relative_path: str,
        max_bytes: int = 1_000_000,
    ) -> str:
        """Reads file content safely from workspace, validating size and path traversal limits."""
        abs_path = (workspace_path / relative_path).resolve()
        # Security check: path traversal prevention
        if not str(abs_path).startswith(str(workspace_path.resolve())):
            raise ValueError(f"Path traversal detected: {relative_path}")

        if not abs_path.exists() or not abs_path.is_file():
            raise FileNotFoundError(f"File not found in workspace: {relative_path}")

        file_size = abs_path.stat().st_size
        if file_size > max_bytes:
            raise RepositoryTooLargeError(
                f"File {relative_path} ({file_size} bytes) exceeds max file size limit of {max_bytes} bytes",
                measured_val=file_size,
                limit_val=max_bytes,
            )

        with open(abs_path, encoding="utf-8", errors="replace") as f:
            return f.read()

    async def cleanup_workspace(self, workspace_path: Path) -> None:
        """Removes the per-job temporary workspace directory from disk."""
        if workspace_path and workspace_path.exists():
            try:
                shutil.rmtree(workspace_path, ignore_errors=True)
                logger.info("Cleaned up temporary scan workspace", workspace=str(workspace_path))
            except Exception as e:
                logger.error("Failed to cleanup scan workspace", workspace=str(workspace_path), error=str(e))
