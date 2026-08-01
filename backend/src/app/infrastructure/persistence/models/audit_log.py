"""SQLAlchemy 2.0 ORM model for SOC 2 Type II Immutable Audit Logs."""

import uuid
from typing import TYPE_CHECKING, Optional
from sqlalchemy import ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.organization import Organization
    from app.infrastructure.persistence.models.user import User


class AuditLog(Base, TimestampMixin):
    """AuditLog entity representing an immutable append-only audit record of security and administrative events."""

    __tablename__ = "audit_logs"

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
    actor_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="User ID performing the action (null for system automated tasks)",
    )
    action: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True, comment="Event action type e.g. USER_LOGIN, ROLE_CHANGE"
    )
    target_type: Mapped[str] = mapped_column(
        String(100), nullable=False, comment="Resource target category e.g. ORGANIZATION, USER"
    )
    target_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    metadata_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="audit_logs")
    actor_user: Mapped[Optional["User"]] = relationship("User", back_populates="audit_logs")

    __table_args__ = (
        Index("ix_audit_logs_org_created", "organization_id", "created_at"),
    )
