"""Domain port interface for Finding persistence and repository querying."""

import uuid
from typing import Protocol

from app.infrastructure.persistence.models.finding import (
    Finding,
    FindingStatus,
    Severity,
)


class FindingRepositoryPort(Protocol):
    """Domain repository interface isolating Finding entity database persistence."""

    async def create_finding(self, finding: Finding) -> Finding:
        """Persists a single Finding record."""
        ...

    async def bulk_create_findings(self, findings: list[Finding]) -> list[Finding]:
        """Persists multiple Finding records in batch."""
        ...

    async def get_by_id(self, finding_id: uuid.UUID) -> Finding | None:
        """Fetches Finding record by ID."""
        ...

    async def list_by_job(
        self,
        job_id: uuid.UUID,
        severity: Severity | None = None,
    ) -> list[Finding]:
        """Lists Finding records for a given ReviewJob with optional severity filter."""
        ...

    async def list_by_organization(
        self,
        organization_id: uuid.UUID,
        status: FindingStatus | None = None,
    ) -> list[Finding]:
        """Lists Finding records for an Organization with optional status filter."""
        ...
