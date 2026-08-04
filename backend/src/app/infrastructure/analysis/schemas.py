"""Pydantic schemas for parsing raw native JSON outputs from static analysis CLI tools."""

from typing import Any

from pydantic import BaseModel, Field


# -------------------------------------------------------------------
# Ruff Output Schema
# -------------------------------------------------------------------
class RuffLocation(BaseModel):
    row: int
    column: int


class RuffEdit(BaseModel):
    content: str
    location: RuffLocation
    end_location: RuffLocation


class RuffFix(BaseModel):
    message: str | None = None
    edits: list[RuffEdit] = Field(default_factory=list)


class RuffIssue(BaseModel):
    code: str
    filename: str
    message: str
    location: RuffLocation
    end_location: RuffLocation
    fix: RuffFix | None = None


# -------------------------------------------------------------------
# Bandit Output Schema
# -------------------------------------------------------------------
class BanditIssue(BaseModel):
    test_id: str
    test_name: str
    filename: str
    line_number: int
    issue_text: str
    issue_severity: str  # HIGH, MEDIUM, LOW
    issue_confidence: str  # HIGH, MEDIUM, LOW
    code: str | None = None


class BanditReport(BaseModel):
    results: list[BanditIssue] = Field(default_factory=list)
    errors: list[Any] = Field(default_factory=list)


# -------------------------------------------------------------------
# ESLint Output Schema
# -------------------------------------------------------------------
class EslintMessage(BaseModel):
    ruleId: str | None = "unknown"
    severity: int  # 1 = warning, 2 = error
    message: str
    line: int = 1
    column: int | None = 1
    endLine: int | None = None
    endColumn: int | None = None


class EslintFileResult(BaseModel):
    filePath: str
    messages: list[EslintMessage] = Field(default_factory=list)


# -------------------------------------------------------------------
# Semgrep Output Schema
# -------------------------------------------------------------------
class SemgrepLocation(BaseModel):
    line: int
    col: int


class SemgrepExtra(BaseModel):
    message: str
    severity: str  # ERROR, WARNING, INFO
    metadata: dict[str, Any] = Field(default_factory=dict)
    lines: str | None = None


class SemgrepMatch(BaseModel):
    check_id: str
    path: str
    start: SemgrepLocation
    end: SemgrepLocation
    extra: SemgrepExtra


class SemgrepReport(BaseModel):
    results: list[SemgrepMatch] = Field(default_factory=list)
    errors: list[Any] = Field(default_factory=list)
