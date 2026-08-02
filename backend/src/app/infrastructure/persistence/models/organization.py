"""SQLAlchemy 2.0 ORM models for Organizations and Organization Memberships."""

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLEnum
from sqlalchemy import ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.audit_log import AuditLog
    from app.infrastructure.persistence.models.repository import Repository
    from app.infrastructure.persistence.models.rule import RuleSet
    from app.infrastructure.persistence.models.user import User


class OrganizationRole(str, enum.Enum):
    """Role-Based Access Control (RBAC) organization member roles."""

    ADMIN = "ADMIN"
    REVIEWER = "REVIEWER"
    DEVELOPER = "DEVELOPER"
    VIEWER = "VIEWER"


class Organization(Base, TimestampMixin):
    """Tenant Organization entity representing the root boundary for multi-tenancy."""

    __tablename__ = "organizations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    github_installation_id: Mapped[int | None] = mapped_column(
        index=True, nullable=True, comment="GitHub App Installation ID bound to this organization"
    )

    # Relationships
    members: Mapped[list["OrganizationMember"]] = relationship(
        "OrganizationMember", back_populates="organization", cascade="all, delete-orphan", lazy="selectin"
    )
    repositories: Mapped[list["Repository"]] = relationship(
        "Repository", back_populates="organization", passive_deletes=True
    )
    rule_sets: Mapped[list["RuleSet"]] = relationship(
        "RuleSet", back_populates="organization", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        "AuditLog", back_populates="organization", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_organizations_created_at", "created_at"),
    )


class OrganizationMember(Base, TimestampMixin):
    """Maps Users to Organizations with assigned RBAC roles."""

    __tablename__ = "organization_members"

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
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[OrganizationRole] = mapped_column(
        SQLEnum(OrganizationRole, native_enum=False),
        default=OrganizationRole.DEVELOPER,
        nullable=False,
    )

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="members")
    user: Mapped["User"] = relationship("User", back_populates="memberships")

    __table_args__ = (
        UniqueConstraint("organization_id", "user_id", name="uq_org_member"),
        Index("ix_org_members_org_user", "organization_id", "user_id"),
    )
