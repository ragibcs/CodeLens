"""SQLAlchemy 2.0 ORM models for Rule Sets and Code Inspection Rules."""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.persistence.models.base import Base, TimestampMixin
from app.infrastructure.persistence.models.finding import Severity

if TYPE_CHECKING:
    from app.infrastructure.persistence.models.finding import Finding
    from app.infrastructure.persistence.models.organization import Organization


class RuleSet(Base, TimestampMixin):
    """RuleSet entity representing a collection of linter and AI analysis rules for a team or organization."""

    __tablename__ = "rule_sets"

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
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship("Organization", back_populates="rule_sets", lazy="selectin")
    rules: Mapped[list["Rule"]] = relationship(
        "Rule", back_populates="rule_set", cascade="all, delete-orphan", lazy="selectin"
    )

    __table_args__ = (
        Index("ix_rule_sets_org_name", "organization_id", "name"),
    )


class Rule(Base, TimestampMixin):
    """Rule entity representing an individual static analysis or AI inspection policy rule."""

    __tablename__ = "rules"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    rule_set_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("rule_sets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    code: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True, comment="Linter rule identifier, e.g. B101"
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    tool: Mapped[str] = mapped_column(
        String(100), nullable=False, index=True, comment="Tool source, e.g. Bandit, Ruff, ESLint"
    )
    severity: Mapped[Severity] = mapped_column(
        SQLEnum(Severity, native_enum=False),
        default=Severity.MEDIUM,
        nullable=False,
    )
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    custom_prompt_instructions: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    rule_set: Mapped["RuleSet"] = relationship("RuleSet", back_populates="rules")
    findings: Mapped[list["Finding"]] = relationship("Finding", back_populates="rule")

    __table_args__ = (
        UniqueConstraint("rule_set_id", "code", "tool", name="uq_ruleset_code_tool"),
    )
