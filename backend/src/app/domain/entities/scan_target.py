"""Domain entities and value objects for Repository Scanning and Target Manifests."""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum


class ScanType(StrEnum):
    """Scan execution type (incremental PR diff vs full repository)."""

    PR_DIFF = "PR_DIFF"
    FULL_REPOSITORY = "FULL_REPOSITORY"


@dataclass(frozen=True)
class DiffHunk:
    """Represents a unified diff hunk for a changed file."""

    old_start: int
    old_lines: int
    new_start: int
    new_lines: int
    header: str
    lines: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ScannedFile:
    """Value object representing an individual file target selected for static/AI inspection."""

    file_path: str
    language: str
    content: str
    is_changed: bool = True
    size_bytes: int = 0
    lines_count: int = 0
    diff_hunks: list[DiffHunk] = field(default_factory=list)


@dataclass(frozen=True)
class ScanTarget:
    """Aggregate value object representing the complete normalized target manifest for a review job."""

    job_id: uuid.UUID
    repository_id: uuid.UUID
    commit_sha: str
    scan_type: ScanType
    files: list[ScannedFile]
    total_files: int
    total_lines: int
    total_size_bytes: int
    base_sha: str | None = None
    pr_number: int | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_dict(self) -> dict:
        """Serializes ScanTarget into a JSON-compatible manifest dictionary."""
        return {
            "job_id": str(self.job_id),
            "repository_id": str(self.repository_id),
            "commit_sha": self.commit_sha,
            "base_sha": self.base_sha,
            "pr_number": self.pr_number,
            "scan_type": self.scan_type.value,
            "total_files": self.total_files,
            "total_lines": self.total_lines,
            "total_size_bytes": self.total_size_bytes,
            "created_at": self.created_at.isoformat(),
            "files": [
                {
                    "file_path": f.file_path,
                    "language": f.language,
                    "is_changed": f.is_changed,
                    "size_bytes": f.size_bytes,
                    "lines_count": f.lines_count,
                    "diff_hunks": [
                        {
                            "old_start": h.old_start,
                            "old_lines": h.old_lines,
                            "new_start": h.new_start,
                            "new_lines": h.new_lines,
                            "header": h.header,
                            "lines": h.lines,
                        }
                        for h in f.diff_hunks
                    ],
                }
                for f in self.files
            ],
        }
