"""SQLAlchemy 2.0 ORM model for ScanManifests."""

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.organization import Organization
    from app.infrastructure.persistence.models.repository import Repository
    from app.infrastructure.persistence.models.review_job import ReviewJob


class ScanManifest(Base, TimestampMixin):
    """ScanManifest entity holding normalized scan target JSON manifests linked to review jobs."""

    __tablename__ = "scan_manifests"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    review_job_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("review_jobs.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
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
    commit_sha: Mapped[str] = mapped_column(String(40), nullable=False)
    scan_type: Mapped[str] = mapped_column(String(50), nullable=False)
    total_files: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_lines: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    manifest_data: Mapped[dict[str, Any]] = mapped_column(
        JSON().with_variant(JSONB, "postgresql"), nullable=False, comment="JSON representation of normalized ScanTarget manifest"
    )

    # Relationships
    review_job: Mapped["ReviewJob"] = relationship("ReviewJob", back_populates="scan_manifest")
    organization: Mapped["Organization"] = relationship("Organization")
    repository: Mapped["Repository"] = relationship("Repository")

    __table_args__ = (
        Index("ix_scan_manifests_org_repo", "organization_id", "repository_id"),
    )
