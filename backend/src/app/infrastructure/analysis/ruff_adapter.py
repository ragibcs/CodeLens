"""Ruff and Bandit static analysis adapter for Python source code."""

import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

import structlog
from pydantic import ValidationError

from app.domain.entities.finding import ScannedFinding
from app.domain.entities.scan_target import ScanTarget
from app.domain.ports.static_analyzer import (
    AnalyzerUnavailableError,
    StaticAnalyzerPort,
)
from app.infrastructure.analysis.schemas import BanditReport, RuffIssue
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.finding import (
    FindingSource,
    FindingStatus,
    Severity,
)

logger = structlog.get_logger("infrastructure.analysis.ruff")


def find_cli_binary(name: str) -> str | None:
    """Finds CLI executable in system PATH or python virtualenv bin directory."""
    path = shutil.which(name)
    if path:
        return path
    venv_bin = Path(sys.executable).parent / name
    if venv_bin.exists() and os.access(venv_bin, os.X_OK):
        return str(venv_bin)
    return None


def map_ruff_severity(code: str) -> Severity:
    """Maps Ruff rule codes to canonical platform Severity levels."""
    prefix = code[:2].upper() if len(code) >= 2 else code.upper()
    if prefix.startswith("S") or prefix.startswith("B") or prefix == "E9":
        return Severity.HIGH
    if prefix.startswith("F") or prefix.startswith("E") or prefix.startswith("W"):
        return Severity.MEDIUM
    return Severity.LOW


def map_bandit_severity(issue_severity: str, issue_confidence: str) -> Severity:
    """Maps Bandit severity and confidence levels to canonical platform Severity levels."""
    sev = issue_severity.upper()
    conf = issue_confidence.upper()
    if sev == "HIGH":
        return Severity.CRITICAL if conf == "HIGH" else Severity.HIGH
    if sev == "MEDIUM":
        return Severity.MEDIUM
    return Severity.LOW


class RuffAdapter(StaticAnalyzerPort):
    """Adapter executing Ruff and Bandit CLI linters against Python scan targets."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    @property
    def name(self) -> str:
        return "Ruff/Bandit"

    def supports(self, language: str) -> bool:
        return language.lower() == "python"

    async def analyze(
        self,
        scan_target: ScanTarget,
        workspace_path: Path,
    ) -> list[ScannedFinding]:
        """Runs ruff check and bandit on Python files in workspace_path."""
        ruff_bin = find_cli_binary("ruff")
        bandit_bin = find_cli_binary("bandit")

        if not ruff_bin and not bandit_bin:
            raise AnalyzerUnavailableError(
                self.name, "Neither 'ruff' nor 'bandit' CLI executables were found in system PATH."
            )

        # Filter Python files from scan target
        py_files = [f.file_path for f in scan_target.files if f.language.lower() == "python"]
        if not py_files:
            return []

        findings: list[ScannedFinding] = []

        # 1. Run Ruff
        if ruff_bin:
            ruff_findings = await self._run_ruff(ruff_bin, py_files, workspace_path)
            findings.extend(ruff_findings)

        # 2. Run Bandit
        if bandit_bin:
            bandit_findings = await self._run_bandit(bandit_bin, py_files, workspace_path)
            findings.extend(bandit_findings)

        return findings

    async def _run_ruff(self, ruff_bin: str, py_files: list[str], workspace_path: Path) -> list[ScannedFinding]:
        findings: list[ScannedFinding] = []
        cmd = [ruff_bin, "check", "--output-format=json"] + py_files
        try:
            async with asyncio.timeout(self._settings.SCAN_GIT_TIMEOUT_SECONDS):
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=workspace_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout_b, _ = await proc.communicate()
                stdout = stdout_b.decode("utf-8", errors="replace")

                if stdout.strip():
                    raw_issues = json.loads(stdout)
                    for raw in raw_issues:
                        try:
                            issue = RuffIssue.model_validate(raw)
                            rel_path = os.path.relpath(issue.filename, workspace_path) if os.path.isabs(issue.filename) else issue.filename
                            findings.append(
                                ScannedFinding(
                                    file_path=rel_path,
                                    line_start=issue.location.row,
                                    line_end=issue.end_location.row,
                                    column_start=issue.location.column,
                                    column_end=issue.end_location.column,
                                    rule_code=issue.code,
                                    tool_name="Ruff",
                                    message=issue.message,
                                    severity=map_ruff_severity(issue.code),
                                    source=FindingSource.STATIC_ANALYSIS,
                                    status=FindingStatus.OPEN,
                                    suggested_fix=issue.fix.message if issue.fix else None,
                                )
                            )
                        except ValidationError as ve:
                            logger.warning("Failed to parse Ruff issue schema", error=str(ve))
        except Exception as e:
            logger.error("Failed executing Ruff subprocess", error=str(e))

        return findings

    async def _run_bandit(self, bandit_bin: str, py_files: list[str], workspace_path: Path) -> list[ScannedFinding]:
        findings: list[ScannedFinding] = []
        cmd = [bandit_bin, "-f", "json", "-r", str(workspace_path)]
        try:
            async with asyncio.timeout(self._settings.SCAN_GIT_TIMEOUT_SECONDS):
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=workspace_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout_b, _ = await proc.communicate()
                stdout = stdout_b.decode("utf-8", errors="replace")

                if stdout.strip():
                    raw_data = json.loads(stdout)
                    report = BanditReport.model_validate(raw_data)
                    for issue in report.results:
                        rel_path = os.path.relpath(issue.filename, workspace_path) if os.path.isabs(issue.filename) else issue.filename
                        findings.append(
                            ScannedFinding(
                                file_path=rel_path,
                                line_start=issue.line_number,
                                line_end=issue.line_number,
                                rule_code=issue.test_id,
                                tool_name="Bandit",
                                message=f"[{issue.test_name}] {issue.issue_text}",
                                severity=map_bandit_severity(issue.issue_severity, issue.issue_confidence),
                                source=FindingSource.STATIC_ANALYSIS,
                                status=FindingStatus.OPEN,
                                code_snippet=issue.code,
                            )
                        )
        except Exception as e:
            logger.error("Failed executing Bandit subprocess", error=str(e))

        return findings
