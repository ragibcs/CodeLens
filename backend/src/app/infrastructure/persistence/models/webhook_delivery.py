"""SQLAlchemy 2.0 ORM model for Webhook Deliveries tracking idempotency."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import DateTime, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.persistence.models.base import Base


class WebhookDelivery(Base):
    """WebhookDelivery entity tracking processed GitHub delivery UUIDs to guarantee idempotency."""

    __tablename__ = "webhook_deliveries"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    delivery_uuid: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Unique UUID provided in X-GitHub-Delivery header",
    )
    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="GitHub event name from X-GitHub-Event header",
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
        index=True,
    )

    __table_args__ = (
        Index("ix_webhook_deliveries_event_created", "event_type", "created_at"),
    )
