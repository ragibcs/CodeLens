"""Integration tests for GitRepositoryFetcher using local Git repository fixtures."""

import subprocess
import uuid
from pathlib import Path

import pytest

from app.domain.ports.repository_fetcher import RepositoryTooLargeError
from app.infrastructure.config.settings import Settings
from app.infrastructure.external.git.git_repository_fetcher import GitRepositoryFetcher


@pytest.fixture
def local_git_repo(tmp_path: Path) -> tuple[Path, str, str]:
    """Creates a local Git repository fixture with two commits."""
    repo_dir = tmp_path / "local_repo"
    repo_dir.mkdir()

    subprocess.run(["git", "init"], cwd=repo_dir, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "TestUser"], cwd=repo_dir, check=True)
    subprocess.run(["git", "config", "user.email", "test@acme.com"], cwd=repo_dir, check=True)

    # Commit 1
    file1 = repo_dir / "file1.py"
    file1.write_text("def first():\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=repo_dir, check=True)
    subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=repo_dir, check=True)

    base_sha = (
        subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo_dir, check=True, capture_output=True, text=True
        )
        .stdout.strip()
    )

    # Commit 2
    file1.write_text("def first():\n    return 42\n", encoding="utf-8")
    file2 = repo_dir / "file2.py"
    file2.write_text("def second():\n    return 'two'\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=repo_dir, check=True)
    subprocess.run(["git", "commit", "-m", "Second commit"], cwd=repo_dir, check=True)

    head_sha = (
        subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo_dir, check=True, capture_output=True, text=True
        )
        .stdout.strip()
    )

    return repo_dir, base_sha, head_sha


@pytest.mark.asyncio
async def test_git_fetcher_clone_diff_and_cleanup(local_git_repo: tuple[Path, str, str], tmp_path: Path) -> None:
    repo_dir, base_sha, head_sha = local_git_repo
    scans_dir = tmp_path / "scans"
    settings = Settings(
        _env_file=None,
        SCAN_WORKSPACE_BASE_DIR=str(scans_dir),
    )
    fetcher = GitRepositoryFetcher(settings=settings)
    job_id = uuid.uuid4()

    # 1. Clone/checkout
    workspace = await fetcher.clone_or_update(
        installation_token="",
        clone_url=str(repo_dir),
        commit_sha=head_sha,
        job_id=job_id,
    )
    assert workspace.exists()
    assert (workspace / "file1.py").exists()

    # 2. List all files
    all_files = await fetcher.list_all_files(workspace)
    assert set(all_files) == {"file1.py", "file2.py"}

    # 3. Get changed files and diff hunks
    changed_files, hunks_map = await fetcher.get_changed_files(workspace, base_sha, head_sha)
    assert set(changed_files) == {"file1.py", "file2.py"}
    assert "file1.py" in hunks_map
    assert len(hunks_map["file1.py"]) >= 1

    # 4. Read file and verify path traversal defense
    content = await fetcher.read_file(workspace, "file1.py")
    assert "return 42" in content

    with pytest.raises(ValueError, match="Path traversal detected"):
        await fetcher.read_file(workspace, "../file1.py")

    # 5. Cleanup
    await fetcher.cleanup_workspace(workspace)
    assert not workspace.exists()


@pytest.mark.asyncio
async def test_git_fetcher_repository_too_large_guardrail(
    local_git_repo: tuple[Path, str, str], tmp_path: Path
) -> None:
    repo_dir, _, head_sha = local_git_repo
    scans_dir = tmp_path / "scans"
    # Set max repo size to 0 MB to trigger guardrail
    settings = Settings(
        _env_file=None,
        SCAN_WORKSPACE_BASE_DIR=str(scans_dir),
        SCAN_MAX_REPO_SIZE_MB=0,
    )
    fetcher = GitRepositoryFetcher(settings=settings)
    job_id = uuid.uuid4()

    with pytest.raises(RepositoryTooLargeError):
        await fetcher.clone_or_update(
            installation_token="",
            clone_url=str(repo_dir),
            commit_sha=head_sha,
            job_id=job_id,
        )

    # Workspace should be cleaned up immediately - verify no orphaned directories
    assert not (scans_dir / str(job_id)).exists()
    assert len(list(scans_dir.glob("*"))) == 0
