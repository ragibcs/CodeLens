"""Integration tests for SQLAlchemy 2.0 ORM models, relationships, and FK constraints."""

import uuid
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.infrastructure.persistence.models import (
    Base,
    Finding,
    FindingSource,
    FindingStatus,
    JobStatus,
    Organization,
    OrganizationMember,
    OrganizationRole,
    Repository,
    ReviewJob,
    Rule,
    RuleSet,
    Severity,
    SizeTier,
    TriggerType,
    User,
)


@pytest.fixture
async def test_db_session() -> AsyncSession:  # type: ignore[misc]
    """Creates a temporary in-memory SQLite database session for model relationship testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_organization_and_user_membership_relationship(
    test_db_session: AsyncSession,
) -> None:
    """Verifies Organization and User creation with OrganizationMember RBAC role mapping."""
    org = Organization(name="Acme Corp", slug="acme-corp")
    user = User(github_user_id=123456, username="jrivera", email="jrivera@acme.com")
    test_db_session.add_all([org, user])
    await test_db_session.flush()

    member = OrganizationMember(
        organization_id=org.id,
        user_id=user.id,
        role=OrganizationRole.ADMIN,
    )
    test_db_session.add(member)
    await test_db_session.commit()

    # Query organization with member relationship
    stmt = select(Organization).where(Organization.id == org.id)
    result = await test_db_session.execute(stmt)
    fetched_org = result.scalar_one()

    assert len(fetched_org.members) == 1
    assert fetched_org.members[0].role == OrganizationRole.ADMIN
    assert fetched_org.members[0].user.username == "jrivera"


@pytest.mark.asyncio
async def test_repository_and_review_job_relationship(
    test_db_session: AsyncSession,
) -> None:
    """Verifies Repository and ReviewJob relationships and size tier classification."""
    org = Organization(name="Beta Team", slug="beta-team")
    test_db_session.add(org)
    await test_db_session.flush()

    repo = Repository(
        organization_id=org.id,
        github_repo_id=789012,
        name="payment-service",
        full_name="BetaTeam/payment-service",
        size_tier=SizeTier.MEDIUM,
    )
    test_db_session.add(repo)
    await test_db_session.flush()

    job = ReviewJob(
        organization_id=org.id,
        repository_id=repo.id,
        status=JobStatus.QUEUED,
        trigger_type=TriggerType.PR,
        commit_sha="a1b2c3d4e5f67890123456789abcdef012345678",
        pr_number=42,
    )
    test_db_session.add(job)
    await test_db_session.commit()

    # Query repository with review jobs
    stmt = select(Repository).where(Repository.id == repo.id)
    result = await test_db_session.execute(stmt)
    fetched_repo = result.scalar_one()

    assert len(fetched_repo.review_jobs) == 1
    assert fetched_repo.review_jobs[0].commit_sha == "a1b2c3d4e5f67890123456789abcdef012345678"
    assert fetched_repo.review_jobs[0].status == JobStatus.QUEUED


@pytest.mark.asyncio
async def test_review_job_findings_cascade_deletion(
    test_db_session: AsyncSession,
) -> None:
    """Verifies that deleting a ReviewJob cascades and deletes associated Finding records."""
    org = Organization(name="Gamma Org", slug="gamma-org")
    test_db_session.add(org)
    await test_db_session.flush()

    repo = Repository(
        organization_id=org.id,
        github_repo_id=999111,
        name="auth-service",
        full_name="GammaOrg/auth-service",
    )
    test_db_session.add(repo)
    await test_db_session.flush()

    job = ReviewJob(
        organization_id=org.id,
        repository_id=repo.id,
        status=JobStatus.COMPLETED,
        commit_sha="c3d4e5f67890123456789abcdef012345678a1b2",
    )
    test_db_session.add(job)
    await test_db_session.flush()

    finding1 = Finding(
        organization_id=org.id,
        review_job_id=job.id,
        source=FindingSource.STATIC_ANALYSIS,
        severity=Severity.HIGH,
        status=FindingStatus.OPEN,
        file_path="src/auth.py",
        line_start=10,
        line_end=12,
        message="Hardcoded password detected",
    )
    finding2 = Finding(
        organization_id=org.id,
        review_job_id=job.id,
        source=FindingSource.AI_REVIEW,
        severity=Severity.MEDIUM,
        status=FindingStatus.OPEN,
        file_path="src/auth.py",
        line_start=45,
        line_end=50,
        message="Unhandled exception risk in async login",
    )
    test_db_session.add_all([finding1, finding2])
    await test_db_session.commit()

    # Confirm findings were persisted
    stmt = select(Finding).where(Finding.review_job_id == job.id)
    findings = (await test_db_session.execute(stmt)).scalars().all()
    assert len(findings) == 2

    # Delete parent ReviewJob
    await test_db_session.delete(job)
    await test_db_session.commit()

    # Verify findings are cascadingly deleted
    findings_after = (await test_db_session.execute(stmt)).scalars().all()
    assert len(findings_after) == 0


@pytest.mark.asyncio
async def test_ruleset_and_rules_mapping(test_db_session: AsyncSession) -> None:
    """Verifies creation of RuleSets and associated Rule definitions."""
    org = Organization(name="Delta Org", slug="delta-org")
    test_db_session.add(org)
    await test_db_session.flush()

    rule_set = RuleSet(
        organization_id=org.id,
        name="Strict Security Ruleset",
        is_default=True,
    )
    test_db_session.add(rule_set)
    await test_db_session.flush()

    rule = Rule(
        rule_set_id=rule_set.id,
        code="B101",
        name="Assert Statement Usage",
        tool="Bandit",
        severity=Severity.HIGH,
    )
    test_db_session.add(rule)
    await test_db_session.commit()

    stmt = select(RuleSet).where(RuleSet.id == rule_set.id)
    fetched_ruleset = (await test_db_session.execute(stmt)).scalar_one()

    assert len(fetched_ruleset.rules) == 1
    assert fetched_ruleset.rules[0].code == "B101"
    assert fetched_ruleset.rules[0].tool == "Bandit"
