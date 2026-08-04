"""Integration tests running real static analysis tool adapters against fixture repositories."""

from pathlib import Path

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.application.services.static_analysis_service import StaticAnalysisService
from app.domain.entities.scan_target import ScannedFile, ScanTarget, ScanType
from app.infrastructure.analysis.ruff_adapter import RuffAdapter
from app.infrastructure.config.settings import Settings
from app.infrastructure.persistence.models import (
    Base,
    Organization,
    Repository,
    ReviewJob,
    TriggerType,
)
from app.infrastructure.persistence.repositories.finding_repository import (
    SQLAlchemyFindingRepository,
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
async def test_ruff_adapter_integration(test_db_session: AsyncSession, tmp_path: Path) -> None:
    # 1. Create DB records
    org = Organization(name="SAST Org", slug="sast-org")
    test_db_session.add(org)
    await test_db_session.flush()

    repo = Repository(
        organization_id=org.id,
        github_repo_id=777222,
        name="sast-target",
        full_name="SASTOrg/sast-target",
    )
    test_db_session.add(repo)
    await test_db_session.flush()

    job = ReviewJob(
        organization_id=org.id,
        repository_id=repo.id,
        trigger_type=TriggerType.PR,
        commit_sha="9876543210987654321098765432109876543210",
        pr_number=5,
    )
    test_db_session.add(job)
    await test_db_session.commit()

    # 2. Create python fixture file with intentional linter issues (unused import)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    py_file = workspace / "vulnerable.py"
    py_file.write_text("import sys\nimport os\n\ndef run():\n    assert True\n", encoding="utf-8")

    scan_target = ScanTarget(
        job_id=job.id,
        repository_id=repo.id,
        commit_sha=job.commit_sha,
        scan_type=ScanType.PR_DIFF,
        files=[
            ScannedFile(
                file_path="vulnerable.py",
                language="Python",
                content=py_file.read_text(),
            )
        ],
        total_files=1,
        total_lines=5,
        total_size_bytes=50,
    )

    # 3. Execute StaticAnalysisService with real RuffAdapter
    settings = Settings(_env_file=None)
    finding_repo = SQLAlchemyFindingRepository(test_db_session)
    ruff_adapter = RuffAdapter(settings)

    service = StaticAnalysisService(
        finding_repo=finding_repo,
        analyzers=[ruff_adapter],
        settings=settings,
    )

    findings = await service.run_static_analysis(scan_target, workspace)

    # 4. Assert findings detected by Ruff (e.g. F401 unused import)
    assert len(findings) >= 1
    assert any("vulnerable.py" in f.file_path for f in findings)
    assert any("Ruff" in f.message or "F401" in f.message for f in findings)
