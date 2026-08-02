"""Pure Domain Entity representation for User and CurrentUser authorization context."""

import uuid
from dataclasses import dataclass, field

from app.infrastructure.persistence.models.organization import OrganizationRole


@dataclass(frozen=True)
class UserDomainEntity:
    """Pure domain entity for User."""

    id: uuid.UUID
    github_user_id: int
    username: str
    email: str | None
    avatar_url: str | None
    is_active: bool = True


@dataclass(frozen=True)
class CurrentUser:
    """Domain object representing the currently authenticated user session and organization RBAC roles."""

    user_id: uuid.UUID
    github_user_id: int
    username: str
    email: str | None
    organization_roles: dict[uuid.UUID, OrganizationRole] = field(default_factory=dict)

    def has_role(self, organization_id: uuid.UUID, required_roles: tuple[OrganizationRole, ...]) -> bool:
        """Checks if current user possesses any of the required RBAC roles for a given organization."""
        user_role = self.organization_roles.get(organization_id)
        if not user_role:
            return False
        return user_role in required_roles
