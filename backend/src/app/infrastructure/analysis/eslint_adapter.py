"""ESLint static analysis adapter for JavaScript and TypeScript source code."""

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
from app.infrastructure.analysis.schemas import EslintFileResult
from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.persistence.models.finding import (
    FindingSource,
    FindingStatus,
    Severity,
)

logger = structlog.get_logger("infrastructure.analysis.eslint")


def find_cli_binary(name: str) -> str | None:
    """Finds CLI executable in system PATH or python virtualenv bin directory."""
    path = shutil.which(name)
    if path:
        return path
    venv_bin = Path(sys.executable).parent / name
    if venv_bin.exists() and os.access(venv_bin, os.X_OK):
        return str(venv_bin)
    return None

SUPPORTED_LANGUAGES = {"javascript", "typescript", "jsx", "tsx"}


def map_eslint_severity(severity_code: int) -> Severity:
    """Maps ESLint integer severity codes (1=warning, 2=error) to canonical platform Severity levels."""
    if severity_code >= 2:
        return Severity.HIGH
    if severity_code == 1:
        return Severity.MEDIUM
    return Severity.LOW


class EslintAdapter(StaticAnalyzerPort):
    """Adapter executing ESLint CLI against JavaScript and TypeScript scan targets."""

    def __init__(self, settings: Settings | None = None, config_path: Path | None = None) -> None:
        self._settings = settings or get_settings()
        self._config_path = config_path or Path("config/eslint-security.json")

    @property
    def name(self) -> str:
        return "ESLint"

    def supports(self, language: str) -> bool:
        return language.lower() in SUPPORTED_LANGUAGES

    async def analyze(
        self,
        scan_target: ScanTarget,
        workspace_path: Path,
    ) -> list[ScannedFinding]:
        """Runs ESLint in JSON format against JS/TS files in workspace_path."""
        eslint_bin = find_cli_binary("eslint")
        npx_bin = find_cli_binary("npx")

        if not eslint_bin and not npx_bin:
            raise AnalyzerUnavailableError(
                self.name, "'eslint' or 'npx' CLI executables were not found in system PATH."
            )

        # Filter JS/TS files from scan target
        jsts_files = [f.file_path for f in scan_target.files if self.supports(f.language)]
        if not jsts_files:
            return []

        # Construct execution command
        if eslint_bin:
            cmd = [eslint_bin, "--format", "json"]
        elif npx_bin:
            cmd = [npx_bin, "--no-install", "eslint", "--format", "json"]
        else:
            return []

        if self._config_path.exists():
            cmd.extend(["--config", str(self._config_path.resolve())])

        cmd.extend(jsts_files)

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

                if stdout.strip() and (stdout.strip().startswith("[") or stdout.strip().startswith("{")):
                    raw_data = json.loads(stdout)
                    file_results = [EslintFileResult.model_validate(item) for item in raw_data]

                    for file_res in file_results:
                        rel_path = (
                            os.path.relpath(file_res.filePath, workspace_path)
                            if os.path.isabs(file_res.filePath)
                            else file_res.filePath
                        )
                        for msg in file_res.messages:
                            findings.append(
                                ScannedFinding(
                                    file_path=rel_path,
                                    line_start=msg.line,
                                    line_end=msg.endLine or msg.line,
                                    column_start=msg.column,
                                    column_end=msg.endColumn,
                                    rule_code=msg.ruleId or "eslint-error",
                                    tool_name="ESLint",
                                    message=msg.message,
                                    severity=map_eslint_severity(msg.severity),
                                    source=FindingSource.STATIC_ANALYSIS,
                                    status=FindingStatus.OPEN,
                                )
                            )
                elif proc.returncode not in (0, 1):
                    err_msg = stderr_b.decode("utf-8", errors="replace")
                    logger.warning("ESLint execution exited with error", code=proc.returncode, stderr=err_msg)

        except (ValidationError, json.JSONDecodeError) as e:
            logger.error("Failed to parse ESLint JSON output", error=str(e))
        except Exception as e:
            logger.error("Failed executing ESLint subprocess", error=str(e))

        return findings
