"""Unit tests for ScanService application service."""

from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.application.services.scan_service import ScanService
from app.domain.entities.scan_target import DiffHunk, ScanType
from app.domain.ports.repository_fetcher import RepositoryFetcherPort
from app.infrastructure.config.settings import Settings
from app.infrastructure.persistence.models import (
    Base,
    Organization,
    Repository,
    ReviewJob,
    TriggerType,
)


@pytest.fixture
async def test_db_session() -> AsyncSession:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest.mark.asyncio
async def test_scan_service_prepare_scan_target_pr_diff(test_db_session: AsyncSession, tmp_path: Path) -> None:
    # 1. Setup DB records
    org = Organization(name="Scan Org", slug="scan-org")
    test_db_session.add(org)
    await test_db_session.flush()

    repo = Repository(
        organization_id=org.id,
        github_repo_id=999111,
        name="scanner-app",
        full_name="ScanOrg/scanner-app",
    )
    test_db_session.add(repo)
    await test_db_session.flush()

    job = ReviewJob(
        organization_id=org.id,
        repository_id=repo.id,
        trigger_type=TriggerType.PR,
        commit_sha="1234567890abcdef1234567890abcdef12345678",
        pr_number=10,
    )
    test_db_session.add(job)
    await test_db_session.commit()

    # 2. Mock Fetcher Port
    mock_fetcher = AsyncMock(spec=RepositoryFetcherPort)
    workspace = tmp_path / str(job.id)
    workspace.mkdir()
    mock_fetcher.clone_or_update.return_value = workspace

    mock_fetcher.get_changed_files.return_value = (
        ["src/main.py"],
        {
            "src/main.py": [
                DiffHunk(
                    old_start=1,
                    old_lines=1,
                    new_start=1,
                    new_lines=2,
                    header="@@ -1,1 +1,2 @@",
                    lines=["-old", "+new"],
                )
            ]
        },
    )
    mock_fetcher.read_file.return_value = "def main():\n    print('hello')\n"

    # 3. Execute ScanService
    settings = Settings(_env_file=None)
    scan_service = ScanService(db_session=test_db_session, fetcher=mock_fetcher, settings=settings)

    scan_target = await scan_service.prepare_scan_target(
        job_id=job.id,
        installation_token="ghs_mock",
        clone_url="https://github.com/ScanOrg/scanner-app.git",
        base_sha_override="base_123",
    )

    # 4. Verify results
    assert scan_target.scan_type == ScanType.PR_DIFF
    assert scan_target.total_files == 1
    assert scan_target.files[0].file_path == "src/main.py"
    assert scan_target.files[0].language == "Python"
    assert len(scan_target.files[0].diff_hunks) == 1

    # Verify cleanup called
    mock_fetcher.cleanup_workspace.assert_called_once_with(workspace)
