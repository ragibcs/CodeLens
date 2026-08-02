"""SQLAlchemy 2.0 ORM model for Event Notifications."""

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.repository import Repository
    from app.infrastructure.persistence.models.review_job import ReviewJob


class NotificationChannel(str, enum.Enum):
    """Notification delivery target channel."""

    GITHUB_CHECK = "GITHUB_CHECK"
    GITHUB_COMMENT = "GITHUB_COMMENT"
    SLACK = "SLACK"
    EMAIL = "EMAIL"


class NotificationStatus(str, enum.Enum):
    """Notification dispatch delivery status."""

    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"


class Notification(Base, TimestampMixin):
    """Notification entity representing a queued or dispatched alert."""

    __tablename__ = "notifications"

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
    review_job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("review_jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    channel: Mapped[NotificationChannel] = mapped_column(
        SQLEnum(NotificationChannel, native_enum=False),
        nullable=False,
    )
    status: Mapped[NotificationStatus] = mapped_column(
        SQLEnum(NotificationStatus, native_enum=False),
        default=NotificationStatus.PENDING,
        nullable=False,
        index=True,
    )
    target_address: Mapped[str] = mapped_column(
        String(1024), nullable=False, comment="Webhook URL, email address, or PR URL"
    )
    payload: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_log: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    repository: Mapped["Repository"] = relationship("Repository", back_populates="notifications")
    review_job: Mapped["ReviewJob"] = relationship("ReviewJob", back_populates="notifications")

    __table_args__ = (
        Index("ix_notifications_org_status", "organization_id", "status"),
    )
