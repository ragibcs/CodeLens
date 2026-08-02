"""SQLAlchemy 2.0 ORM model for Repositories and Size Tier classification."""

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, Boolean, ForeignKey, Index, Integer, String
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.notification import Notification
    from app.infrastructure.persistence.models.organization import Organization
    from app.infrastructure.persistence.models.review_job import ReviewJob


class SizeTier(str, enum.Enum):
    """Repository size tier classification dictating scan SLA and limits."""

    SMALL = "SMALL"        # <10k LOC
    MEDIUM = "MEDIUM"      # 10k-100k LOC
    LARGE = "LARGE"        # 100k-500k LOC
    MONOREPO = "MONOREPO"  # >500k LOC


class Repository(Base, TimestampMixin):
    """Repository entity representing a synchronized GitHub source repository."""

    __tablename__ = "repositories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    github_repo_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False, unique=True, index=True, comment="GitHub Repository Account ID"
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    default_branch: Mapped[str] = mapped_column(String(255), default="main", nullable=False)
    is_private: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    size_tier: Mapped[SizeTier] = mapped_column(
        SQLEnum(SizeTier, native_enum=False),
        default=SizeTier.SMALL,
        nullable=False,
    )
    lines_of_code: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    file_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="repositories", lazy="selectin")
    review_jobs: Mapped[list["ReviewJob"]] = relationship(
        "ReviewJob", back_populates="repository", cascade="all, delete-orphan", lazy="selectin"
    )
    notifications: Mapped[list["Notification"]] = relationship(
        "Notification", back_populates="repository", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_repositories_org_created", "organization_id", "created_at"),
    )
