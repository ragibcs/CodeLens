"""SQLAlchemy 2.0 implementation of FindingRepositoryPort."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.ports.finding_repository import FindingRepositoryPort
from app.infrastructure.persistence.models.finding import (
    Finding,
    FindingStatus,
    Severity,
)


class SQLAlchemyFindingRepository(FindingRepositoryPort):
    """SQLAlchemy implementation of FindingRepositoryPort for PostgreSQL."""

    def __init__(self, db_session: AsyncSession) -> None:
        self._db = db_session

    async def create_finding(self, finding: Finding) -> Finding:
        """Persists a single Finding record."""
        self._db.add(finding)
        await self._db.flush()
        return finding

    async def bulk_create_findings(self, findings: list[Finding]) -> list[Finding]:
        """Persists multiple Finding records in batch."""
        if not findings:
            return []
        self._db.add_all(findings)
        await self._db.flush()
        return findings

    async def get_by_id(self, finding_id: uuid.UUID) -> Finding | None:
        """Fetches Finding record by ID."""
        return await self._db.get(Finding, finding_id)

    async def list_by_job(
        self,
        job_id: uuid.UUID,
        severity: Severity | None = None,
    ) -> list[Finding]:
        """Lists Finding records for a given ReviewJob with optional severity filter."""
        stmt = select(Finding).where(Finding.review_job_id == job_id)
        if severity:
            stmt = stmt.where(Finding.severity == severity)
        stmt = stmt.order_by(Finding.line_start.asc())
        result = await self._db.execute(stmt)
        return list(result.scalars().all())

    async def list_by_organization(
        self,
        organization_id: uuid.UUID,
        status: FindingStatus | None = None,
    ) -> list[Finding]:
        """Lists Finding records for an Organization with optional status filter."""
        stmt = select(Finding).where(Finding.organization_id == organization_id)
        if status:
            stmt = stmt.where(Finding.status == status)
        stmt = stmt.order_by(Finding.created_at.desc())
        result = await self._db.execute(stmt)
        return list(result.scalars().all())
