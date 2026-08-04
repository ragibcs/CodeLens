"""Domain entity and value objects representing normalized code review findings."""

from dataclasses import dataclass

from app.infrastructure.persistence.models.finding import (
    FindingSource,
    FindingStatus,
    Severity,
)


@dataclass(frozen=True)
class ScannedFinding:
    """Domain value object representing a normalized finding produced by static analysis or AI inspection."""

    file_path: str
    line_start: int
    line_end: int
    rule_code: str
    tool_name: str
    message: str
    severity: Severity
    source: FindingSource = FindingSource.STATIC_ANALYSIS
    status: FindingStatus = FindingStatus.OPEN
    column_start: int | None = None
    column_end: int | None = None
    suggested_fix: str | None = None
    code_snippet: str | None = None
    confidence_score: float | None = None
