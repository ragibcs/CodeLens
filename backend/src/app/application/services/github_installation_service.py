"""Application service for processing GitHub App installation and repository sync webhooks."""


import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.external.github.schemas import (
    GithubInstallationEvent,
    GithubRepository,
)
from app.infrastructure.persistence.models.organization import Organization
from app.infrastructure.persistence.models.repository import Repository, SizeTier

logger = structlog.get_logger("application.github_installation")


class GithubInstallationService:
    """Service handling GitHub App installation lifecycle events and repository discovery."""

    def __init__(self, db_session: AsyncSession) -> None:
        self._db = db_session

    async def handle_installation_event(self, event: GithubInstallationEvent) -> None:
        """Processes 'installation' event (created, deleted, suspend, unsuspend)."""
        installation_id = event.installation.id
        action = event.action

        logger.info("Processing GitHub installation webhook event", action=action, installation_id=installation_id)

        if action == "created" and event.repositories:
            await self._sync_installation_repositories(installation_id, event.repositories)
        elif action == "deleted":
            await self._handle_installation_deleted(installation_id)

        await self._db.commit()

    async def _sync_installation_repositories(
        self, installation_id: int, repositories: list[GithubRepository]
    ) -> None:
        """Synchronizes repositories discovered during installation to database."""
        for repo_data in repositories:
            owner_login = repo_data.owner.login

            # Find matching Organization by github_installation_id or slug
            stmt = select(Organization).where(
                (Organization.github_installation_id == installation_id)
                | (Organization.slug == owner_login.lower())
            )
            result = await self._db.execute(stmt)
            org = result.scalar_one_or_none()

            # If organization does not exist yet, create it
            if org is None:
                org = Organization(
                    name=owner_login,
                    slug=owner_login.lower(),
                    github_installation_id=installation_id,
                )
                self._db.add(org)
                await self._db.flush()
            elif org.github_installation_id != installation_id:
                org.github_installation_id = installation_id
                await self._db.flush()

            # Upsert Repository
            repo_stmt = select(Repository).where(Repository.github_repo_id == repo_data.id)
            repo_result = await self._db.execute(repo_stmt)
            repo = repo_result.scalar_one_or_none()

            if repo is None:
                repo = Repository(
                    organization_id=org.id,
                    github_repo_id=repo_data.id,
                    name=repo_data.name,
                    full_name=repo_data.full_name,
                    default_branch=repo_data.default_branch,
                    is_private=repo_data.private,
                    size_tier=SizeTier.SMALL,
                )
                self._db.add(repo)
                logger.info("Created repository from GitHub installation", repo_name=repo.full_name)
            else:
                repo.name = repo_data.name
                repo.full_name = repo_data.full_name
                repo.default_branch = repo_data.default_branch
                repo.is_private = repo_data.private
                logger.info("Updated repository from GitHub installation", repo_name=repo.full_name)

    async def _handle_installation_deleted(self, installation_id: int) -> None:
        """Unbinds github_installation_id from Organization when GitHub App is uninstalled."""
        stmt = select(Organization).where(Organization.github_installation_id == installation_id)
        result = await self._db.execute(stmt)
        orgs = result.scalars().all()
        for org in orgs:
            org.github_installation_id = None
            logger.info("Unbound GitHub installation from Organization", org_id=str(org.id))
