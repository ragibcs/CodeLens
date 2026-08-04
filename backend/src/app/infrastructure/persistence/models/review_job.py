"""SQLAlchemy 2.0 ORM model for Review Jobs and Job Lifecycle State Machine."""

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.finding import Finding
    from app.infrastructure.persistence.models.notification import Notification
    from app.infrastructure.persistence.models.repository import Repository
    from app.infrastructure.persistence.models.scan_manifest import ScanManifest


class JobStatus(str, enum.Enum):
    """Review job lifecycle state machine status matching Phase 2 system design."""

    QUEUED = "QUEUED"
    CLONING = "CLONING"
    STATIC_ANALYSIS = "STATIC_ANALYSIS"
    AI_REVIEW = "AI_REVIEW"
    AGGREGATING = "AGGREGATING"
    REPORT_READY = "REPORT_READY"
    NOTIFIED = "NOTIFIED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class TriggerType(str, enum.Enum):
    """Review job trigger mechanism."""

    PR = "PR"
    MANUAL = "MANUAL"
    SCHEDULED = "SCHEDULED"


class ReviewJob(Base, TimestampMixin):
    """ReviewJob entity representing an execution instance of the code review pipeline."""

    __tablename__ = "review_jobs"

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
    repository_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("repositories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[JobStatus] = mapped_column(
        SQLEnum(JobStatus, native_enum=False),
        default=JobStatus.QUEUED,
        nullable=False,
        index=True,
    )
    trigger_type: Mapped[TriggerType] = mapped_column(
        SQLEnum(TriggerType, native_enum=False),
        default=TriggerType.PR,
        nullable=False,
    )
    commit_sha: Mapped[str] = mapped_column(String(40), nullable=False, index=True)
    pr_number: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    queued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    repository: Mapped["Repository"] = relationship("Repository", back_populates="review_jobs", lazy="selectin")
    scan_manifest: Mapped["ScanManifest | None"] = relationship(
        "ScanManifest", back_populates="review_job", uselist=False, cascade="all, delete-orphan", lazy="selectin"
    )
    findings: Mapped[list["Finding"]] = relationship(
        "Finding", back_populates="review_job", cascade="all, delete-orphan", lazy="selectin"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        "Notification", back_populates="review_job", cascade="all, delete-orphan", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_review_jobs_org_status", "organization_id", "status"),
        Index("ix_review_jobs_repo_created", "repository_id", "created_at"),
    )
