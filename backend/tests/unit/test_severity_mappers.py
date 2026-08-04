"""Unit tests for tool-specific severity mapping functions and Pydantic schema validation."""

import json

from app.infrastructure.analysis.eslint_adapter import map_eslint_severity
from app.infrastructure.analysis.ruff_adapter import (
    map_bandit_severity,
    map_ruff_severity,
)
from app.infrastructure.analysis.schemas import (
    BanditReport,
    RuffIssue,
)
from app.infrastructure.analysis.semgrep_adapter import map_semgrep_severity
from app.infrastructure.persistence.models.finding import Severity


def test_map_ruff_severity() -> None:
    assert map_ruff_severity("S101") == Severity.HIGH
    assert map_ruff_severity("B001") == Severity.HIGH
    assert map_ruff_severity("E901") == Severity.HIGH
    assert map_ruff_severity("F401") == Severity.MEDIUM
    assert map_ruff_severity("E501") == Severity.MEDIUM
    assert map_ruff_severity("I001") == Severity.LOW


def test_map_bandit_severity() -> None:
    assert map_bandit_severity("HIGH", "HIGH") == Severity.CRITICAL
    assert map_bandit_severity("HIGH", "MEDIUM") == Severity.HIGH
    assert map_bandit_severity("MEDIUM", "HIGH") == Severity.MEDIUM
    assert map_bandit_severity("LOW", "LOW") == Severity.LOW


def test_map_eslint_severity() -> None:
    assert map_eslint_severity(2) == Severity.HIGH
    assert map_eslint_severity(1) == Severity.MEDIUM
    assert map_eslint_severity(0) == Severity.LOW


def test_map_semgrep_severity() -> None:
    assert map_semgrep_severity("ERROR") == Severity.HIGH
    assert map_semgrep_severity("WARNING") == Severity.MEDIUM
    assert map_semgrep_severity("INFO") == Severity.LOW


def test_ruff_schema_validation() -> None:
    raw_ruff_json = """
    [
        {
            "code": "F401",
            "filename": "/tmp/scans/job1/main.py",
            "message": "`os` imported but unused",
            "location": {"row": 1, "column": 1},
            "end_location": {"row": 1, "column": 10},
            "fix": {"message": "Remove unused import", "edits": []}
        }
    ]
    """
    data = json.loads(raw_ruff_json)
    issue = RuffIssue.model_validate(data[0])
    assert issue.code == "F401"
    assert issue.location.row == 1


def test_bandit_schema_validation() -> None:
    raw_bandit_json = """
    {
        "errors": [],
        "results": [
            {
                "code": "assert True",
                "filename": "/tmp/scans/job1/test.py",
                "issue_confidence": "HIGH",
                "issue_severity": "HIGH",
                "issue_text": "Use of assert detected",
                "line_number": 10,
                "test_id": "B101",
                "test_name": "assert_used"
            }
        ]
    }
    """
    report = BanditReport.model_validate_json(raw_bandit_json)
    assert len(report.results) == 1
    assert report.results[0].test_id == "B101"
