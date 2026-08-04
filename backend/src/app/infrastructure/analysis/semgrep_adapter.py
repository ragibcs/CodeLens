"""Semgrep static analysis adapter for multi-language security auditing."""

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
from app.infrastructure.analysis.schemas import SemgrepReport
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.finding import (
    FindingSource,
    FindingStatus,
    Severity,
)

logger = structlog.get_logger("infrastructure.analysis.semgrep")


def find_cli_binary(name: str) -> str | None:
    """Finds CLI executable in system PATH or python virtualenv bin directory."""
    path = shutil.which(name)
    if path:
        return path
    venv_bin = Path(sys.executable).parent / name
    if venv_bin.exists() and os.access(venv_bin, os.X_OK):
        return str(venv_bin)
    return None

SEMGREP_SUPPORTED_LANGUAGES = {
    "python",
    "javascript",
    "typescript",
    "jsx",
    "tsx",
    "go",
    "java",
    "kotlin",
    "c",
    "c++",
    "c#",
    "ruby",
    "php",
    "rust",
    "terraform",
    "dockerfile",
}


def map_semgrep_severity(severity_str: str) -> Severity:
    """Maps Semgrep string severity levels (ERROR, WARNING, INFO) to canonical platform Severity levels."""
    sev = severity_str.upper()
    if sev == "ERROR":
        return Severity.HIGH
    if sev == "WARNING":
        return Severity.MEDIUM
    return Severity.LOW


class SemgrepAdapter(StaticAnalyzerPort):
    """Adapter executing Semgrep CLI with security-audit rule packs."""

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()

    @property
    def name(self) -> str:
        return "Semgrep"

    def supports(self, language: str) -> bool:
        return language.lower() in SEMGREP_SUPPORTED_LANGUAGES

    async def analyze(
        self,
        scan_target: ScanTarget,
        workspace_path: Path,
    ) -> list[ScannedFinding]:
        """Runs Semgrep security rules in JSON format against workspace_path."""
        semgrep_bin = find_cli_binary("semgrep")
        if not semgrep_bin:
            raise AnalyzerUnavailableError(
                self.name, "'semgrep' CLI executable was not found in system PATH."
            )

        supported_files = [f.file_path for f in scan_target.files if self.supports(f.language)]
        if not supported_files:
            return []

        cmd = [
            semgrep_bin,
            "--config",
            "p/security-audit",
            "--config",
            "p/owasp-top-ten",
            "--json",
            str(workspace_path),
        ]

        findings: list[ScannedFinding] = []

        try:
            async with asyncio.timeout(self._settings.SCAN_GIT_TIMEOUT_SECONDS):
                proc = await asyncio.create_subprocess_exec(
                    *cmd,
                    cwd=workspace_path,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout_b, stderr_b = await proc.communicate()
                stdout = stdout_b.decode("utf-8", errors="replace")

                if stdout.strip():
                    raw_data = json.loads(stdout)
                    report = SemgrepReport.model_validate(raw_data)

                    for match in report.results:
                        rel_path = (
                            os.path.relpath(match.path, workspace_path)
                            if os.path.isabs(match.path)
                            else match.path
                        )
                        findings.append(
                            ScannedFinding(
                                file_path=rel_path,
                                line_start=match.start.line,
                                line_end=match.end.line,
                                column_start=match.start.col,
                                column_end=match.end.col,
                                rule_code=match.check_id,
                                tool_name="Semgrep",
                                message=match.extra.message,
                                severity=map_semgrep_severity(match.extra.severity),
                                source=FindingSource.STATIC_ANALYSIS,
                                status=FindingStatus.OPEN,
                                code_snippet=match.extra.lines,
                            )
                        )
                elif proc.returncode != 0:
                    err_msg = stderr_b.decode("utf-8", errors="replace")
                    logger.warning("Semgrep execution failed", code=proc.returncode, stderr=err_msg)

        except (ValidationError, json.JSONDecodeError) as e:
            logger.error("Failed to parse Semgrep JSON output", error=str(e))
        except Exception as e:
            logger.error("Failed executing Semgrep subprocess", error=str(e))

        return findings
