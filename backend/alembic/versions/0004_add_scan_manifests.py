"""Add scan_manifests table for repository scanner output.

Revision ID: 0004_add_scan_manifests
Revises: 0003_add_webhook_deliveries
Create Date: 2026-08-02 13:00:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# Revision identifiers
revision: str = "0004_add_scan_manifests"
down_revision: Union[str, None] = "0003_add_webhook_deliveries"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "scan_manifests",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("review_job_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("review_jobs.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("repository_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False),
        sa.Column("commit_sha", sa.String(length=40), nullable=False),
        sa.Column("scan_type", sa.String(length=50), nullable=False),
        sa.Column("total_files", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_lines", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_size_bytes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("manifest_data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_scan_manifests_review_job_id", "scan_manifests", ["review_job_id"])
    op.create_index("ix_scan_manifests_organization_id", "scan_manifests", ["organization_id"])
    op.create_index("ix_scan_manifests_repository_id", "scan_manifests", ["repository_id"])
    op.create_index("ix_scan_manifests_org_repo", "scan_manifests", ["organization_id", "repository_id"])


def downgrade() -> None:
    op.drop_table("scan_manifests")
