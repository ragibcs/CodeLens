"""Add webhook_deliveries table for idempotency.

Revision ID: 0003_add_webhook_deliveries
Revises: 0002_add_refresh_tokens
Create Date: 2026-08-02 02:00:00.000000
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# Revision identifiers
revision: str = "0003_add_webhook_deliveries"
down_revision: Union[str, None] = "0002_add_refresh_tokens"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "webhook_deliveries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("delivery_uuid", sa.String(length=255), nullable=False, unique=True),
        sa.Column("event_type", sa.String(length=100), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_webhook_deliveries_delivery_uuid", "webhook_deliveries", ["delivery_uuid"])
    op.create_index("ix_webhook_deliveries_created_at", "webhook_deliveries", ["created_at"])
    op.create_index("ix_webhook_deliveries_event_created", "webhook_deliveries", ["event_type", "created_at"])


def downgrade() -> None:
    op.drop_table("webhook_deliveries")
