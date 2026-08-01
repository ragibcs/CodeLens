"""Development Reference Data Seeder Script.

SEEDS ONLY IMMUTABLE REFERENCE/CONFIGURATION DATA:
- Default System RuleSets
- Default Linter & SAST Rule Definitions (Bandit, Ruff, ESLint, Semgrep)

STRICT COMPLIANCE MANDATE (ragib.md):
NEVER SEED USERS, ORGANIZATIONS, REPOSITORIES, REVIEW JOBS, FINDINGS, OR ANALYTICS.
THIS SCRIPT IS FOR LOCAL DEV / STAGING CONFIGURATION SEEDING ONLY.
"""

import asyncio
import sys
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.config.settings import get_settings
from app.infrastructure.persistence.db import init_db, get_async_session_factory
from app.infrastructure.persistence.models.organization import Organization
from app.infrastructure.persistence.models.rule import Rule, RuleSet
from app.infrastructure.persistence.models.finding import Severity


DEFAULT_RULES = [
    {
        "code": "B101",
        "name": "Assert Statement Usage",
        "tool": "Bandit",
        "severity": Severity.HIGH,
        "custom_prompt_instructions": "Flag use of assert in non-test code as asserts can be optimized away with -O.",
    },
    {
        "code": "B307",
        "name": "Use of eval()",
        "tool": "Bandit",
        "severity": Severity.CRITICAL,
        "custom_prompt_instructions": "Identify dynamic code execution via eval() or exec() which permits arbitrary code execution.",
    },
    {
        "code": "E501",
        "name": "Line Too Long",
        "tool": "Ruff",
        "severity": Severity.LOW,
        "custom_prompt_instructions": "Recommend wrapping lines exceeding maximum configured width.",
    },
    {
        "code": "no-eval",
        "name": "Disallow eval() in JS/TS",
        "tool": "ESLint",
        "severity": Severity.CRITICAL,
        "custom_prompt_instructions": "Flag eval() in JavaScript/TypeScript codebase.",
    },
    {
        "code": "python.lang.security.audit.sqli",
        "name": "SQL Injection Risk",
        "tool": "Semgrep",
        "severity": Severity.CRITICAL,
        "custom_prompt_instructions": "Detect string formatting or interpolation inside raw database query executions.",
    },
]


async def seed_reference_data() -> None:
    """Seeds default reference rulesets and rule definitions into database."""
    print("[INFO] Starting Reference Configuration Seeder...")

    settings = get_settings()
    init_db(settings)
    session_factory = get_async_session_factory()

    async with session_factory() as session:
        # Create System Configuration Tenant Organization if not present
        system_org_id = uuid4()
        system_org = Organization(
            id=system_org_id,
            name="System Reference Configuration",
            slug="system-reference-config",
        )
        session.add(system_org)
        await session.flush()

        # Create Default RuleSet
        rule_set = RuleSet(
            id=uuid4(),
            organization_id=system_org_id,
            name="Platform Default Ruleset (Python, JS/TS, Security)",
            description="Global reference configuration specifying baseline static analysis rules and severity tiers.",
            is_default=True,
        )
        session.add(rule_set)
        await session.flush()

        # Create System Rules
        for r_data in DEFAULT_RULES:
            rule = Rule(
                id=uuid4(),
                rule_set_id=rule_set.id,
                code=r_data["code"],
                name=r_data["name"],
                tool=r_data["tool"],
                severity=r_data["severity"],
                custom_prompt_instructions=r_data["custom_prompt_instructions"],
            )
            session.add(rule)

        await session.commit()
        print(f"[SUCCESS] Seeded 1 Reference RuleSet and {len(DEFAULT_RULES)} System Rules.")


if __name__ == "__main__":
    asyncio.run(seed_reference_data())
