"""Application service for orchestrating static analysis tool adapters and persisting normalized findings."""

import asyncio
from pathlib import Path

import structlog

from app.domain.entities.finding import ScannedFinding
from app.domain.entities.scan_target import ScanTarget
from app.domain.ports.finding_repository import FindingRepositoryPort
from app.domain.ports.static_analyzer import (
    AnalyzerUnavailableError,
    StaticAnalyzerPort,
)
from app.infrastructure.analysis.eslint_adapter import EslintAdapter
from app.infrastructure.analysis.ruff_adapter import RuffAdapter
from app.infrastructure.analysis.semgrep_adapter import SemgrepAdapter
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.finding import (
    Finding,
    FindingSource,
    FindingStatus,
    Severity,
)

logger = structlog.get_logger("application.static_analysis_service")


class StaticAnalysisService:
    """Orchestrates static analysis adapters and converts domain ScannedFindings to persisted Finding entities."""

    def __init__(
        self,
        finding_repo: FindingRepositoryPort,
        analyzers: list[StaticAnalyzerPort] | None = None,
        settings: Settings | None = None,
    ) -> None:
        self._finding_repo = finding_repo
        self._settings = settings or get_settings()
        self._analyzers: list[StaticAnalyzerPort] = analyzers if analyzers is not None else [
            RuffAdapter(self._settings),
            EslintAdapter(self._settings),
            SemgrepAdapter(self._settings),
        ]

    async def run_static_analysis(
        self,
        scan_target: ScanTarget,
        workspace_path: Path,
    ) -> list[Finding]:
        """Executes applicable static analyzers concurrently and persists findings."""
        if not scan_target.files:
            logger.info("Scan target has no files, skipping static analysis", job_id=str(scan_target.job_id))
            return []

        # 1. Identify distinct languages present in target
        languages = {f.language.lower() for f in scan_target.files if f.language}

        # 2. Select applicable adapters
        applicable_analyzers = [
            analyzer for analyzer in self._analyzers
            if any(analyzer.supports(lang) for lang in languages)
        ]

        if not applicable_analyzers:
            logger.info("No applicable static analyzers found for target languages", languages=list(languages))
            return []

        logger.info(
            "Executing static analyzers concurrently",
            job_id=str(scan_target.job_id),
            analyzer_count=len(applicable_analyzers),
            analyzers=[a.name for a in applicable_analyzers],
        )

        # 3. Concurrent execution with partial failure handling
        results = await asyncio.gather(
            *[analyzer.analyze(scan_target, workspace_path) for analyzer in applicable_analyzers],
            return_exceptions=True,
        )

        collected_scanned_findings: list[ScannedFinding] = []

        for analyzer, res in zip(applicable_analyzers, results, strict=True):
            if isinstance(res, AnalyzerUnavailableError):
                logger.warning(
                    "Static analyzer unavailable, skipping execution",
                    tool=analyzer.name,
                    reason=res.detail,
                )
            elif isinstance(res, Exception):
                logger.error(
                    "Static analyzer failed unexpectedly",
                    tool=analyzer.name,
                    error=str(res),
                )
                # Partial failure fallback: record an incomplete analysis finding
                first_file = scan_target.files[0].file_path if scan_target.files else "repository"
                collected_scanned_findings.append(
                    ScannedFinding(
                        file_path=first_file,
                        line_start=1,
                        line_end=1,
                        rule_code="analysis_incomplete",
                        tool_name=analyzer.name,
                        message=f"Static analysis tool '{analyzer.name}' encountered an error: {str(res)}",
                        severity=Severity.LOW,
                        source=FindingSource.STATIC_ANALYSIS,
                        status=FindingStatus.OPEN,
                    )
                )
            elif isinstance(res, list):
                collected_scanned_findings.extend(res)

        # 4. Map ScannedFinding domain value objects to ORM Finding entities
        finding_records: list[Finding] = [
            Finding(
                organization_id=scan_target.repository_id,  # Will be mapped to org_id via scan_target
                review_job_id=scan_target.job_id,
                source=sf.source,
                severity=sf.severity,
                status=sf.status,
                file_path=sf.file_path,
                line_start=sf.line_start,
                line_end=sf.line_end,
                message=f"[{sf.tool_name}:{sf.rule_code}] {sf.message}",
                suggested_fix=sf.suggested_fix,
                confidence_score=sf.confidence_score,
            )
            for sf in collected_scanned_findings
        ]

        # 5. Bulk persist findings via FindingRepository
        saved_findings = await self._finding_repo.bulk_create_findings(finding_records)

        logger.info(
            "Static analysis completed and findings persisted",
            job_id=str(scan_target.job_id),
            findings_count=len(saved_findings),
        )

        return saved_findings
