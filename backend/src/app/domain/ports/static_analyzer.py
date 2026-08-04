"""Domain port interface for pluggable static analysis tool adapters."""

from pathlib import Path
from typing import Protocol

from app.domain.entities.finding import ScannedFinding
from app.domain.entities.scan_target import ScanTarget


class AnalyzerError(Exception):
    """Base domain exception for static analysis tool failures."""

    pass


class AnalyzerUnavailableError(AnalyzerError):
    """Raised when a static analysis CLI tool is missing or unexecutable in the environment."""

    def __init__(self, tool_name: str, detail: str) -> None:
        super().__init__(f"Static analysis tool '{tool_name}' is unavailable: {detail}")
        self.tool_name = tool_name
        self.detail = detail


class AnalyzerTimeoutError(AnalyzerError):
    """Raised when static analyzer subprocess execution exceeds configured timeout."""

    pass


class StaticAnalyzerPort(Protocol):
    """Domain port interface isolating static code inspection tools."""

    @property
    def name(self) -> str:
        """Name of the static analyzer tool (e.g. Ruff, ESLint, Semgrep)."""
        ...

    def supports(self, language: str) -> bool:
        """Returns True if this analyzer supports inspecting files written in language."""
        ...

    async def analyze(
        self,
        scan_target: ScanTarget,
        workspace_path: Path,
    ) -> list[ScannedFinding]:
        """Runs static analysis against workspace files and returns normalized ScannedFindings."""
        ...
