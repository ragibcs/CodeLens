"""SQLAlchemy 2.0 ORM model for Users."""

import uuid
from typing import TYPE_CHECKING, List, Optional
from sqlalchemy import BigInteger, Boolean, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.organization import OrganizationMember
    from app.infrastructure.persistence.models.audit_log import AuditLog


class User(Base, TimestampMixin):
    """User entity representing authenticated platform users linked to GitHub SSO profiles."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    github_user_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False, unique=True, index=True, comment="GitHub User Account ID"
    )
    username: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    memberships: Mapped[List["OrganizationMember"]] = relationship(
        "OrganizationMember", back_populates="user", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[List["AuditLog"]] = relationship(
        "AuditLog", back_populates="actor_user", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_users_github_id_active", "github_user_id", "is_active"),
    )
