"""Unit tests for StaticAnalysisService application service."""

import uuid
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from app.application.services.static_analysis_service import StaticAnalysisService
from app.domain.entities.finding import ScannedFinding
from app.domain.entities.scan_target import ScannedFile, ScanTarget, ScanType
from app.domain.ports.finding_repository import FindingRepositoryPort
from app.domain.ports.static_analyzer import (
    AnalyzerUnavailableError,
    StaticAnalyzerPort,
)
from app.infrastructure.config.settings import Settings
from app.infrastructure.persistence.models.finding import (
    FindingSource,
    FindingStatus,
    Severity,
)


@pytest.fixture
def mock_scan_target() -> ScanTarget:
    return ScanTarget(
        job_id=uuid.uuid4(),
        repository_id=uuid.uuid4(),
        commit_sha="1234567890123456789012345678901234567890",
        scan_type=ScanType.PR_DIFF,
        files=[
            ScannedFile(
                file_path="main.py",
                language="Python",
                content="import os\n",
            )
        ],
        total_files=1,
        total_lines=1,
        total_size_bytes=10,
    )


@pytest.mark.asyncio
async def test_static_analysis_service_success(mock_scan_target: ScanTarget, tmp_path: Path) -> None:
    mock_repo = AsyncMock(spec=FindingRepositoryPort)
    mock_repo.bulk_create_findings.side_effect = lambda findings: findings

    mock_analyzer = AsyncMock(spec=StaticAnalyzerPort)
    mock_analyzer.name = "MockPythonAnalyzer"
    mock_analyzer.supports.return_value = True
    mock_analyzer.analyze.return_value = [
        ScannedFinding(
            file_path="main.py",
            line_start=1,
            line_end=1,
            rule_code="F401",
            tool_name="MockPythonAnalyzer",
            message="Unused import",
            severity=Severity.MEDIUM,
            source=FindingSource.STATIC_ANALYSIS,
            status=FindingStatus.OPEN,
        )
    ]

    settings = Settings(_env_file=None)
    service = StaticAnalysisService(
        finding_repo=mock_repo,
        analyzers=[mock_analyzer],
        settings=settings,
    )

    findings = await service.run_static_analysis(mock_scan_target, tmp_path)

    assert len(findings) == 1
    assert "F401" in findings[0].message
    assert mock_repo.bulk_create_findings.called


@pytest.mark.asyncio
async def test_static_analysis_service_analyzer_unavailable_handled_gracefully(
    mock_scan_target: ScanTarget, tmp_path: Path
) -> None:
    mock_repo = AsyncMock(spec=FindingRepositoryPort)
    mock_repo.bulk_create_findings.side_effect = lambda findings: findings

    mock_analyzer = AsyncMock(spec=StaticAnalyzerPort)
    mock_analyzer.name = "MissingTool"
    mock_analyzer.supports.return_value = True
    mock_analyzer.analyze.side_effect = AnalyzerUnavailableError("MissingTool", "Binary not found")

    settings = Settings(_env_file=None)
    service = StaticAnalysisService(
        finding_repo=mock_repo,
        analyzers=[mock_analyzer],
        settings=settings,
    )

    findings = await service.run_static_analysis(mock_scan_target, tmp_path)
    # Should skip unavailable analyzer gracefully without failing or generating false errors
    assert len(findings) == 0


@pytest.mark.asyncio
async def test_static_analysis_service_analyzer_unexpected_failure_fallback(
    mock_scan_target: ScanTarget, tmp_path: Path
) -> None:
    mock_repo = AsyncMock(spec=FindingRepositoryPort)
    mock_repo.bulk_create_findings.side_effect = lambda findings: findings

    mock_analyzer = AsyncMock(spec=StaticAnalyzerPort)
    mock_analyzer.name = "CrashingTool"
    mock_analyzer.supports.return_value = True
    mock_analyzer.analyze.side_effect = RuntimeError("Subprocess crashed")

    settings = Settings(_env_file=None)
    service = StaticAnalysisService(
        finding_repo=mock_repo,
        analyzers=[mock_analyzer],
        settings=settings,
    )

    findings = await service.run_static_analysis(mock_scan_target, tmp_path)

    # Should record an analysis_incomplete fallback finding
    assert len(findings) == 1
    assert "analysis_incomplete" in findings[0].message
    assert "Subprocess crashed" in findings[0].message
