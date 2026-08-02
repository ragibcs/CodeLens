"""SQLAlchemy 2.0 ORM model for Findings and Severity Tiers."""

import enum
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.review_job import ReviewJob
    from app.infrastructure.persistence.models.rule import Rule


class FindingSource(str, enum.Enum):
    """Source component that identified the code issue."""

    STATIC_ANALYSIS = "STATIC_ANALYSIS"
    AI_REVIEW = "AI_REVIEW"


class Severity(str, enum.Enum):
    """Canonical severity level of an identified finding."""

    INFO = "INFO"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class FindingStatus(str, enum.Enum):
    """Developer triage and resolution status for a finding."""

    OPEN = "OPEN"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    RESOLVED = "RESOLVED"
    FALSE_POSITIVE = "FALSE_POSITIVE"


class Finding(Base, TimestampMixin):
    """Finding entity representing an identified code defect, SAST vulnerability, or AI recommendation."""

    __tablename__ = "findings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    review_job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("review_jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rule_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rules.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Foreign key to Rule (nullable for AI-only findings)",
    )
    source: Mapped[FindingSource] = mapped_column(
        SQLEnum(FindingSource, native_enum=False),
        nullable=False,
    )
    severity: Mapped[Severity] = mapped_column(
        SQLEnum(Severity, native_enum=False),
        nullable=False,
        index=True,
    )
    status: Mapped[FindingStatus] = mapped_column(
        SQLEnum(FindingStatus, native_enum=False),
        default=FindingStatus.OPEN,
        nullable=False,
        index=True,
    )
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    line_start: Mapped[int] = mapped_column(Integer, nullable=False)
    line_end: Mapped[int] = mapped_column(Integer, nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_fix: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Relationships
    review_job: Mapped["ReviewJob"] = relationship("ReviewJob", back_populates="findings")
    rule: Mapped[Optional["Rule"]] = relationship("Rule", back_populates="findings")

    __table_args__ = (
        Index("ix_findings_job_severity", "review_job_id", "severity"),
        Index("ix_findings_org_status_severity", "organization_id", "status", "severity"),
        Index("ix_findings_file_line", "file_path", "line_start"),
    )
