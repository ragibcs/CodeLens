# AI Code Review Platform — Claude Code Build Prompt Library

This document contains **32 self-contained, enterprise-grade prompts** — one per development phase — designed to be pasted individually into Claude Code to build the "AI Code Review Platform" incrementally, safely, and to a professional standard.

## How to use this library

1. Run phases **in order**. Do not skip a phase.
2. Paste **one phase prompt at a time** into Claude Code.
3. Wait for Claude Code to finish, review its output/explanation, run the tests it generated, and only then proceed to the next phase.
4. Each prompt is self-contained: it restates the global architecture context so it can be run in a fresh Claude Code session if needed.
5. Never let Claude Code skip tests, logging, error handling, or documentation — this is enforced explicitly in every prompt below.

## Global Project Context (referenced by every phase)

- **Product**: Enterprise AI-powered code review platform. Connects to GitHub, scans repositories, runs static analysis + AI-based review, produces reports, dashboards, and notifications.
- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic v2, PostgreSQL 16, Redis 7, Celery 5 for background jobs.
- **Frontend**: React 18 + TypeScript, Vite, TanStack Query, Zustand, Recharts/Chart.js, TailwindCSS.
- **AI Layer**: Anthropic Claude API (via official Python SDK) for code review reasoning; pluggable provider interface so other LLMs can be added later.
- **Infra**: Docker, Docker Compose (dev), Kubernetes manifests (prod), GitHub Actions CI/CD, Prometheus + Grafana for monitoring, structured JSON logging.
- **Architecture**: Clean Architecture / Hexagonal, layered as `api → service → domain → repository → infrastructure`, SOLID, DRY, KISS, YAGNI, Dependency Injection throughout, Repository Pattern for all persistence access.
- **Repo root**: `ai-code-review-platform/` with `backend/`, `frontend/`, `infra/`, `docs/`, `.github/`.

---

```markdown
# PHASE 1 — Requirement Analysis

## Act as
A Senior Staff Software Engineer and Business/Systems Analyst with 15+ years of experience scoping enterprise SaaS platforms.

## Objective
Produce a complete, unambiguous, enterprise-grade Requirements Specification for the "AI Code Review Platform" — a system that connects to GitHub, scans repositories, runs static analysis and AI-driven code review, and surfaces results via dashboards, reports, and notifications. This phase produces documentation ONLY — no application code.

## Business Requirements
- The platform must serve enterprise engineering teams who need automated, consistent, auditable code review at pull-request and full-repository scale.
- Must support multiple organizations/teams (multi-tenant from day one, even if only single-tenant is deployed initially).
- Must integrate with GitHub (OAuth App + GitHub App) as the primary source control provider, with an abstraction that permits GitLab/Bitbucket later.
- Must produce human-readable and machine-readable (JSON) review reports.
- Must support role-based access: Admin, Reviewer, Developer, Viewer.
- Must provide dashboards showing code quality trends, security findings, and reviewer/AI agreement metrics.
- Must be auditable: every AI suggestion and static-analysis finding must be traceable to a specific commit, file, and line.

## Technical Requirements
- Document functional requirements (FRs) and non-functional requirements (NFRs) separately, each with a unique ID (FR-001, NFR-001, etc.).
- Document all external integrations (GitHub REST/GraphQL API, GitHub Webhooks, Anthropic Claude API).
- Document data retention, compliance (SOC2-readiness, GDPR data handling for source code and PII), and audit logging requirements as NFRs.
- Document SLAs: p95 API response time < 300ms for read endpoints, review job completion time targets by repo size tier (Small/Medium/Large).
- Document the multi-tenancy model (organization → team → repository → user hierarchy).
- Document out-of-scope items explicitly (e.g., "IDE plugin support is out of scope for v1").

## Architecture Rules
- Do not propose implementation details (frameworks, libraries) in this phase — that belongs to Phase 2/3. This phase is requirements only.
- Requirements must be traceable: each FR must map to at least one later phase number in this prompt library.

## Coding Rules
- N/A for this phase (no code is produced). However, the requirements MUST explicitly state that all future code must follow Clean Architecture, SOLID, DRY, KISS, YAGNI, Repository Pattern, Service Layer, Dependency Injection, full type hints, PEP8 (backend) and ESLint/Prettier (frontend) — bake this into NFR-001 "Code Quality Standards".

## Folder Scope
- Create: `docs/requirements/`

## Files Allowed to Modify
- `docs/requirements/*.md`
- `docs/requirements/traceability-matrix.md`

## Files Forbidden to Modify
- Any file outside `docs/requirements/` (no application code exists yet; do not scaffold prematurely).

## Implementation Details
Produce the following files:
1. `docs/requirements/functional-requirements.md` — numbered FR list grouped by domain (Auth, GitHub Integration, Scanning, Static Analysis, AI Review, Reporting, Dashboard, Notifications, Admin).
2. `docs/requirements/non-functional-requirements.md` — numbered NFR list grouped by category (Performance, Security, Scalability, Reliability, Observability, Compliance, Maintainability, Code Quality Standards).
3. `docs/requirements/personas-and-use-cases.md` — user personas (Org Admin, Team Lead, Developer, Security Auditor) and 10+ concrete use-case narratives with pre/post-conditions.
4. `docs/requirements/glossary.md` — canonical definitions (e.g., "Finding", "Review Job", "Severity", "Rule Set").
5. `docs/requirements/traceability-matrix.md` — table mapping every FR/NFR to the phase(s) in this 32-phase plan that will implement it.

## Edge Cases
- Private repositories with restricted GitHub App permissions.
- Monorepos with 100k+ files.
- Repositories using unsupported languages (must degrade gracefully to "unsupported" status, not fail silently).
- Rate-limited GitHub API responses.
- Users removed from GitHub org mid-scan (must not corrupt an in-flight review job).

## Security Requirements
- State explicit requirements for secrets handling (GitHub tokens, Anthropic API keys) — never logged, never stored in plaintext, encrypted at rest.
- State requirement for least-privilege GitHub App permission scopes.
- State requirement for PII handling in source code (author emails, commit messages) under GDPR.

## Performance Requirements
- Define SLA tiers by repository size (LOC/file count) with target scan completion times.
- Define concurrent review job limits per organization tier.

## Testing
- N/A (no code). Instead, require a "Definition of Ready" checklist per FR that later QA phases will use to derive test cases.

## Documentation
- All five files above, cross-linked, written in clear enterprise technical-writing style with numbered, greppable IDs.

## Definition of Done
- All FRs and NFRs have unique IDs, are testable/verifiable, and are mapped in the traceability matrix to at least one later phase.
- No implementation/code exists yet.
- A reviewer unfamiliar with the project can read these 5 docs and understand exactly what is being built and why.

## Git Commit
docs(requirements): add functional and non-functional requirements, personas, glossary, and traceability matrix

## Branch Name
docs/phase-01-requirement-analysis

## PR Title
Phase 1: Requirement Analysis — Functional & Non-Functional Specification

## PR Description
This PR establishes the complete requirements baseline for the AI Code Review Platform. It defines functional requirements (FR-xxx), non-functional requirements (NFR-xxx) including code-quality and security constraints, user personas/use cases, a canonical glossary, and a full traceability matrix mapping every requirement to its implementing phase in the 32-phase build plan. No application code is introduced in this PR. Reviewers should verify completeness, testability, and unambiguous wording of every requirement before Phase 2 begins.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 2 — System Design

## Act as
A Solution Architect and Senior Staff Software Engineer specializing in distributed, event-driven SaaS systems.

## Objective
Produce a complete System Design document for the AI Code Review Platform, translating Phase 1's requirements into a concrete system-level design: components, data flow, sequence diagrams, integration contracts, and capacity planning. Documentation only — no application code.

## Business Requirements
- Design must satisfy every FR/NFR from `docs/requirements/` (Phase 1). Reference FR/NFR IDs directly in the design doc.
- Design must support incremental scanning (PR-triggered) and full-repository scanning (scheduled/manual).
- Design must support pluggable static-analysis tools and pluggable LLM providers.

## Technical Requirements
- Define system components: API Gateway/Backend (FastAPI), Worker Pool (Celery), Static Analysis Runner, AI Review Orchestrator, GitHub Webhook Receiver, Notification Service, Report Generator, PostgreSQL (system of record), Redis (queue + cache), Object Storage (S3-compatible, for large scan artifacts/logs).
- Define the review job lifecycle state machine: `queued → cloning → static_analysis → ai_review → aggregating → report_ready → notified → completed | failed`.
- Define the webhook ingestion flow (GitHub → Webhook Receiver → signature verification → event queue → job dispatch).
- Define data flow diagrams (as Mermaid diagrams in Markdown) for: (a) PR review flow, (b) full repo scan flow, (c) notification flow.
- Define capacity/scale targets: concurrent review jobs, webhook throughput, DB read/write ratios.

## Architecture Rules
- Use event-driven architecture between the webhook receiver and the worker pool (queue-based, not synchronous HTTP calls).
- Every external integration point (GitHub, Anthropic API, Notification providers) must be designed behind an interface/port so adapters can be swapped (Hexagonal Architecture, Ports & Adapters).
- No component may directly access another component's database tables — all cross-component data access goes through a defined service interface.

## Coding Rules
- N/A (design doc only), but explicitly document that Phase 3+ implementation MUST follow Clean Architecture layering: `api/` (controllers/routers) → `services/` (use cases) → `domain/` (entities, value objects) → `repositories/` (interfaces) → `infrastructure/` (DB, external API adapters).

## Folder Scope
- Create: `docs/design/`

## Files Allowed to Modify
- `docs/design/*.md`
- `docs/design/diagrams/*.mmd`

## Files Forbidden to Modify
- `docs/requirements/` (read-only reference in this phase)
- Any application code folders (none exist yet)

## Implementation Details
Produce:
1. `docs/design/system-design.md` — full narrative design, component responsibilities, and how each maps back to FR/NFR IDs.
2. `docs/design/diagrams/component-diagram.mmd` — Mermaid component diagram.
3. `docs/design/diagrams/pr-review-sequence.mmd` — Mermaid sequence diagram for PR-triggered review.
4. `docs/design/diagrams/full-scan-sequence.mmd` — Mermaid sequence diagram for full repo scan.
5. `docs/design/diagrams/job-state-machine.mmd` — Mermaid state diagram for review job lifecycle.
6. `docs/design/capacity-plan.md` — throughput/latency targets and scaling levers (horizontal worker scaling, DB read replicas, cache TTLs).
7. `docs/design/integration-contracts.md` — request/response contracts (conceptual, not code) for GitHub webhook payloads consumed and Anthropic API usage patterns.

## Edge Cases
- Webhook delivery duplication (GitHub retries) — design must specify idempotency key strategy.
- Partial job failure (static analysis succeeds, AI review fails) — design must specify partial-result persistence and retry semantics.
- Backpressure when worker pool is saturated — design must specify queue depth limits and shed/throttle strategy.

## Security Requirements
- Design must show webhook signature verification (HMAC) as a mandatory step before any payload is trusted.
- Design must show secrets (GitHub App private key, Anthropic API key) sourced from a secrets manager, never from source-controlled config.
- Design must show tenant isolation at the data layer (organization_id scoping on every query path).

## Performance Requirements
- Document target p95 latencies per API endpoint category (read vs. write vs. long-running trigger).
- Document worker autoscaling triggers based on queue depth.

## Testing
- N/A (design doc). Require an explicit "Design Review Checklist" section confirming every NFR-Performance and NFR-Security item from Phase 1 has a corresponding design decision.

## Documentation
- All 7 files above, internally consistent, cross-referencing Phase 1 FR/NFR IDs by number.

## Definition of Done
- Every component in the component diagram has documented responsibilities, inputs, outputs, and failure modes.
- Every FR/NFR from Phase 1 is referenced at least once in `system-design.md`.
- Diagrams render correctly as valid Mermaid syntax.

## Git Commit
docs(design): add system design, sequence/state diagrams, capacity plan, and integration contracts

## Branch Name
docs/phase-02-system-design

## PR Title
Phase 2: System Design — Components, Data Flow, and Capacity Planning

## PR Description
This PR defines the system-level design of the AI Code Review Platform: core components, event-driven data flow for PR and full-repo scans, the review job state machine, integration contracts for GitHub and Anthropic APIs, and capacity/scale targets. Every design decision is traced back to the FR/NFR IDs established in Phase 1. No application code is introduced. Reviewers should verify the design fully covers all Phase 1 requirements and that failure/edge-case handling is explicit.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 3 — Software Architecture

## Act as
A Solution Architect and Senior Staff Software Engineer specializing in Clean Architecture and Domain-Driven Design for Python/TypeScript systems.

## Objective
Translate the System Design (Phase 2) into a concrete Software Architecture: layering rules, module boundaries, dependency direction, DI strategy, and coding conventions that every subsequent implementation phase must obey. Documentation only — no application code except illustrative pseudocode snippets.

## Business Requirements
- Architecture must allow independent teams to work on Static Analysis Engine, AI Review Engine, and Frontend without merge conflicts or hidden coupling.
- Architecture must allow swapping the AI provider (Anthropic → another vendor) without touching domain or API layers.

## Technical Requirements
- Define the four architecture layers for the backend: `domain`, `application (services/use-cases)`, `infrastructure (adapters)`, `interface (api routers, CLI, workers)`.
- Define dependency rule: dependencies point inward only (`interface → application → domain`; `infrastructure` implements `domain`-defined interfaces, and is injected in at composition root).
- Define the Dependency Injection strategy (constructor injection via FastAPI `Depends`, a composition root module per service).
- Define the Repository Pattern contract: every persistence-touching use case depends on an abstract repository interface defined in `domain/repositories/`, implemented in `infrastructure/persistence/`.
- Define frontend architecture: feature-folder structure, container/presentational component split, TanStack Query for server state, Zustand for client/UI state only.
- Define cross-cutting concerns strategy: logging, error handling, config, and how they are injected without violating layering (e.g., logger as an injected port, not a global import).

## Architecture Rules
- No `infrastructure` import may appear inside `domain/` or `application/` modules — enforce via a documented lint rule (import-linter/dependency-cruiser) to be wired in Phase 4/20.
- All cross-layer communication uses interfaces/Protocols (Python `typing.Protocol` or ABC) defined in `domain`.
- Every use case (application service) has exactly one public method (`execute`/`__call__`) — Command/Query pattern.

## Coding Rules
- Full type hints everywhere (Python), `mypy --strict` target documented.
- PEP8 + Black + isort for backend; ESLint (airbnb-typescript base) + Prettier for frontend — documented as mandatory, to be enforced in Phase 4/20/32 tooling.
- SOLID responsibilities per module documented with a 1-paragraph justification each.

## Folder Scope
- Create: `docs/architecture/`

## Files Allowed to Modify
- `docs/architecture/*.md`
- `docs/architecture/adr/*.md` (Architecture Decision Records)

## Files Forbidden to Modify
- `docs/requirements/`, `docs/design/` (read-only references)

## Implementation Details
Produce:
1. `docs/architecture/software-architecture.md` — full layering rules, dependency direction diagram (Mermaid), DI strategy, Repository Pattern contract, illustrative pseudocode (not runnable) for one use case end-to-end (e.g., `TriggerRepositoryScan`).
2. `docs/architecture/frontend-architecture.md` — feature-folder layout, state management boundaries, data-fetching conventions.
3. `docs/architecture/adr/0001-clean-architecture-layering.md`
4. `docs/architecture/adr/0002-repository-pattern-and-di.md`
5. `docs/architecture/adr/0003-pluggable-ai-provider-strategy.md`
6. `docs/architecture/coding-standards.md` — concrete, enforceable rules (naming, file size limits, max function length, docstring format, commit message convention) referencing PEP8/ESLint/Prettier.

## Edge Cases
- How a use case that needs two repositories (e.g., Scan + Finding) is composed without violating single-responsibility.
- How background workers (Celery tasks) reuse the same application services as the API layer (shared composition root, no duplicated business logic).

## Security Requirements
- Document that all secrets/config access goes through a single `Settings`/`Config` port injected at the composition root — never `os.environ` scattered through business logic.

## Performance Requirements
- Document that repository interfaces must support pagination and streaming (async generators) by contract, to avoid full-table loads by construction.

## Testing
- Document the test-doubling strategy per layer: domain/application tested with in-memory fakes of repository interfaces; infrastructure tested with real DB via testcontainers (to be implemented in Phase 21/22).

## Documentation
- All 6 files above, with ADRs following standard ADR format (Context, Decision, Consequences).

## Definition of Done
- Every subsequent phase can be implemented by referencing this document without ambiguity about where code belongs.
- Dependency direction is unambiguous and diagrammed.
- ADRs are numbered, dated, and status-tagged (Accepted).

## Git Commit
docs(architecture): define clean architecture layering, DI strategy, and coding standards

## Branch Name
docs/phase-03-software-architecture

## PR Title
Phase 3: Software Architecture — Layering, DI, Repository Pattern, and Coding Standards

## PR Description
This PR establishes the binding software architecture for both backend and frontend: Clean Architecture layering with a strict inward dependency rule, constructor-based Dependency Injection, the Repository Pattern contract for all persistence access, a pluggable AI-provider strategy, and enforceable coding standards. Three ADRs capture the key decisions and their trade-offs. This document is the contract every future implementation phase must follow. No runnable application code is introduced.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 4 — Folder Structure

## Act as
A Senior Staff Software Engineer responsible for repository scaffolding and developer experience.

## Objective
Create the full monorepo folder/file skeleton for the AI Code Review Platform exactly matching the architecture defined in Phase 3, with placeholder-free `__init__.py`/`index.ts` files, root tooling configs, and a working (but empty/stub-free) project skeleton that installs and lints successfully. No business logic yet — but every file created must be real and functional (e.g., a real `pyproject.toml`, not a placeholder).

## Business Requirements
- New engineers must be able to `git clone`, run one setup script, and have linting/formatting/type-checking work immediately.

## Technical Requirements
- Create monorepo root: `ai-code-review-platform/` containing `backend/`, `frontend/`, `infra/`, `docs/` (already populated from Phases 1–3), `.github/`.
- Backend skeleton (`backend/src/app/`): `domain/`, `application/`, `infrastructure/`, `interface/api/`, `interface/workers/`, `infrastructure/persistence/`, `infrastructure/external/`, `tests/unit/`, `tests/integration/`, `tests/e2e/`.
- Frontend skeleton (`frontend/src/`): `features/`, `components/`, `hooks/`, `stores/`, `services/`, `types/`, `tests/`.
- Root tooling: `backend/pyproject.toml` (Poetry, with real dependency versions for FastAPI/SQLAlchemy/Celery/pytest/mypy/black/isort/ruff), `backend/.flake8` or `ruff.toml`, `frontend/package.json` (real, with React/TS/Vite/ESLint/Prettier/Vitest deps), `.editorconfig`, `.gitignore`, `.pre-commit-config.yaml`.
- Root `README.md` with real setup instructions (not "TODO").
- `import-linter`/`dependency-cruiser` config enforcing the Phase 3 dependency-direction rule (fails CI if `domain` imports `infrastructure`).

## Architecture Rules
- Folder names and nesting must exactly match `docs/architecture/software-architecture.md` and `frontend-architecture.md`. Any deviation must be called out and justified inline, not silently done differently.

## Coding Rules
- `pyproject.toml` must configure Black, isort, ruff, mypy with strict settings matching Phase 3 standards.
- `package.json` must configure ESLint (airbnb-typescript + React hooks plugin) and Prettier matching Phase 3 standards.
- Every generated Python package folder has a real (non-empty where meaningful) `__init__.py`; every TS feature folder has a real `index.ts` barrel file.

## Folder Scope
- Create: `backend/`, `frontend/`, `infra/` root skeletons.

## Files Allowed to Modify
- All newly created skeleton files under `backend/`, `frontend/`, `infra/`, plus root `README.md`, `.gitignore`, `.editorconfig`, `.pre-commit-config.yaml`.

## Files Forbidden to Modify
- `docs/` (read-only reference from prior phases).

## Implementation Details
- Generate `backend/pyproject.toml` with actual pinned dependency versions current as of the project's Python 3.12 target (FastAPI, SQLAlchemy[asyncio], asyncpg, alembic, pydantic, pydantic-settings, celery, redis, httpx, structlog, pytest, pytest-asyncio, mypy, ruff, black, isort, import-linter).
- Generate `frontend/package.json` with actual pinned dependency versions (react, react-dom, typescript, vite, @tanstack/react-query, zustand, recharts, tailwindcss, eslint + plugins, prettier, vitest, @testing-library/react).
- Generate `.pre-commit-config.yaml` wiring black/isort/ruff/mypy (backend) and eslint/prettier (frontend, via a local hook).
- Generate `backend/importlinter.ini` (or `.importlinter`) with contracts enforcing domain independence.
- Verify (via bash_tool-equivalent instructions) that `poetry install` (backend) and `npm install` (frontend) succeed and that `poetry run ruff check .` / `npm run lint` pass with zero errors on the empty skeleton.

## Edge Cases
- Ensure empty directories that Git won't track get a `.gitkeep` only where genuinely no file exists yet (avoid this wherever a real `__init__.py`/`index.ts` can serve the purpose instead).

## Security Requirements
- `.gitignore` must exclude `.env`, `*.pem`, `__pycache__`, `node_modules`, `dist`, `.venv`, secrets files.
- Add a `.env.example` (no real secrets) documenting required environment variables for later phases.

## Performance Requirements
- N/A at this phase (no runtime code).

## Testing
- Add `backend/tests/unit/.gitkeep`-equivalent real bootstrap: a `backend/tests/conftest.py` with a working pytest fixture stub for future DB sessions (real, minimal, not a placeholder function that does nothing meaningful — it should at least configure `pytest-asyncio` mode).
- Add `frontend/src/tests/setup.ts` real Vitest + Testing Library setup file.
- Confirm `poetry run pytest` and `npm run test` both execute successfully with zero tests collected (not zero because of a broken config).

## Documentation
- Update root `README.md` with: project overview, prerequisites, setup steps (`poetry install`, `npm install`, `pre-commit install`), how to run lint/type-check/tests, and a link to `docs/architecture/software-architecture.md`.

## Definition of Done
- `poetry install`, `npm install`, `poetry run ruff check .`, `npm run lint`, `poetry run mypy .`, `poetry run pytest`, `npm run test` all succeed with no errors.
- Folder structure matches Phase 3 architecture doc exactly.

## Git Commit
chore(scaffold): initialize backend/frontend monorepo skeleton with tooling and lint/type-check config

## Branch Name
chore/phase-04-folder-structure

## PR Title
Phase 4: Folder Structure — Monorepo Scaffold with Working Tooling

## PR Description
This PR scaffolds the full monorepo skeleton (backend Clean Architecture layers, frontend feature-folder structure, infra placeholder) with real, working tooling configuration: Poetry + Ruff/Black/isort/mypy for the backend, npm + ESLint/Prettier/Vitest for the frontend, pre-commit hooks, and an import-linter contract enforcing the Phase 3 dependency-direction rule. No business logic is introduced. Reviewers should confirm `poetry install`, `npm install`, and all lint/type-check/test commands succeed on a clean clone.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 5 — Backend Setup

## Act as
A Senior Backend Engineer specializing in FastAPI and async Python services.

## Objective
Stand up a running FastAPI application with a real composition root, health-check endpoint, structured logging, configuration management wiring, and an async DB connection pool — fully functional, not a placeholder app.

## Business Requirements
- The backend must boot locally and in containers with a single command and expose a real `/health` endpoint reflecting true DB/Redis connectivity (not a hardcoded `{"status": "ok"}`).

## Technical Requirements
- Implement `backend/src/app/interface/api/main.py` as the FastAPI entrypoint using the application factory pattern (`create_app()`).
- Implement `backend/src/app/infrastructure/config/settings.py` using `pydantic-settings` reading from environment variables (`.env` for local dev), covering: `DATABASE_URL`, `REDIS_URL`, `ANTHROPIC_API_KEY`, `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY`, `ENVIRONMENT`, `LOG_LEVEL`.
- Implement `backend/src/app/infrastructure/persistence/db.py` with an async SQLAlchemy engine + async session factory, connection pooling configured for production (pool_size, max_overflow), and a FastAPI dependency `get_db_session()`.
- Implement `backend/src/app/infrastructure/logging/logger.py` using `structlog` configured for JSON output in production and human-readable console output in development.
- Implement a real `/health` endpoint (`GET /api/v1/health`) that checks DB connectivity (`SELECT 1`) and Redis connectivity (`PING`), returning per-dependency status and overall status with correct HTTP status codes (200 healthy, 503 degraded).
- Implement global exception handling middleware that catches unhandled exceptions, logs them with a correlation/request ID, and returns a standardized JSON error envelope (this is a minimal version; full Error Handling is Phase 19).
- Add request-ID middleware (generate/propagate `X-Request-ID`) wired into the structlog context.
- Wire CORS middleware with an explicit, config-driven allow-list (no wildcard in non-dev environments).

## Architecture Rules
- `main.py` is the only place allowed to construct infrastructure objects directly (composition root); everything else receives dependencies via `Depends`.
- No business logic in this phase — this is infrastructure bootstrapping only.

## Coding Rules
- Full type hints; `mypy --strict` must pass.
- All I/O is `async`/`await`; no blocking calls in the request path.
- Follow the Phase 3 layering strictly: this phase only touches `interface/api/` and `infrastructure/`.

## Folder Scope
- `backend/src/app/interface/api/`
- `backend/src/app/infrastructure/config/`
- `backend/src/app/infrastructure/persistence/db.py`
- `backend/src/app/infrastructure/logging/`

## Files Allowed to Modify
- All files under the folder scope above, plus `backend/pyproject.toml` (add any newly needed dependency), `.env.example`.

## Files Forbidden to Modify
- `backend/src/app/domain/`, `backend/src/app/application/` (no business logic yet), `docs/`.

## Implementation Details
- `create_app()` registers: settings, logging config, exception handlers, CORS, request-ID middleware, and routers (health router only for now).
- `Settings` class validates required secrets are present at startup and fails fast with a clear error message if missing (never silently defaults a production secret).
- DB engine uses `asyncpg` driver; session factory yields `AsyncSession` with `expire_on_commit=False`.
- Add a `backend/src/app/interface/api/routers/health.py` with the `/health` route wired via `APIRouter`.

## Edge Cases
- DB unreachable at startup: app must still boot (so `/health` can report the failure) rather than crash-looping.
- Missing required env var: fail fast at startup with a descriptive `ConfigError`, not a cryptic `KeyError`.
- Redis unreachable: `/health` reports `redis: unhealthy` without taking down the whole process.

## Security Requirements
- Secrets are never logged, even at DEBUG level (implement a structlog processor that redacts known secret field names).
- CORS origins are environment-driven, defaulting to empty/deny in production.

## Performance Requirements
- DB pool sized via config (`DB_POOL_SIZE`, `DB_MAX_OVERFLOW`), default reasonable values documented.
- `/health` endpoint must respond in under 200ms under normal conditions (measure with a timeout on each sub-check).

## Testing
- Unit tests for `Settings` validation (missing var raises `ConfigError`).
- Integration test for `/health` endpoint using a real test Postgres/Redis (via testcontainers or docker-compose test services) verifying both the healthy and degraded paths.
- All new code must have ≥90% test coverage; enforce via `pytest --cov` threshold in this phase's CI-local run (real CI wiring is Phase 26).

## Documentation
- `docs/architecture/backend-bootstrap.md` explaining startup sequence, config variables (table: name, required, default, description), and how `/health` should be interpreted by ops.
- Update root `README.md` "Running the backend" section with real commands (`poetry run uvicorn app.interface.api.main:app --reload`).

## Definition of Done
- `uvicorn` boots the app locally against a real local Postgres/Redis.
- `GET /api/v1/health` returns accurate live status for both dependencies.
- `mypy --strict`, `ruff check`, and all new tests pass.

## Git Commit
feat(backend): bootstrap FastAPI app with config, async DB pool, structured logging, and health check

## Branch Name
feature/phase-05-backend-setup

## PR Title
Phase 5: Backend Setup — FastAPI Bootstrap, Config, DB Pool, Logging, Health Check

## PR Description
This PR stands up the runnable FastAPI backend skeleton: an application factory composition root, pydantic-settings-based configuration with fail-fast validation, an async SQLAlchemy engine/session factory, structlog-based JSON logging with secret redaction, request-ID propagation, baseline exception handling middleware, and a real `/health` endpoint that checks live DB and Redis connectivity. No domain/business logic is introduced. Reviewers should verify the app boots against local Postgres/Redis and that `/health` correctly reflects degraded states.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 6 — Database Design

## Act as
A Senior Database Engineer and Backend Architect specializing in PostgreSQL schema design for multi-tenant SaaS.

## Objective
Design and implement the full relational schema (SQLAlchemy 2.0 models + Alembic migrations) for the AI Code Review Platform, covering organizations, users, repositories, review jobs, findings, rules, and notifications — fully normalized, indexed, and migration-versioned.

## Business Requirements
- Schema must support multi-tenancy (organization-scoped data isolation) per Phase 1 FR/NFR.
- Schema must retain full audit history of findings and AI review outputs for compliance.

## Technical Requirements
- Design tables: `organizations`, `users`, `organization_members` (role: admin/reviewer/developer/viewer), `repositories`, `review_jobs`, `findings`, `rules`, `rule_sets`, `notifications`, `audit_logs`.
- `review_jobs` includes `status` (enum matching the Phase 2 state machine), `trigger_type` (pr/manual/scheduled), `commit_sha`, `pr_number` (nullable), timestamps (`queued_at`, `started_at`, `completed_at`).
- `findings` includes `source` (static_analysis/ai_review), `severity` (info/low/medium/high/critical), `file_path`, `line_start`, `line_end`, `rule_id` (FK, nullable for AI-only findings), `message`, `suggested_fix` (nullable), `status` (open/acknowledged/resolved/false_positive), FK to `review_jobs`.
- Add appropriate composite indexes (e.g., `(organization_id, created_at)`, `(review_job_id, severity)`) and foreign keys with `ON DELETE` semantics chosen deliberately (e.g., cascade findings when a review_job is deleted, restrict deleting an organization with active repositories).
- Implement SQLAlchemy 2.0 declarative models under `backend/src/app/infrastructure/persistence/models/`, using `Mapped`/`mapped_column` typed style.
- Implement Alembic migration setup (`backend/alembic/`) with an initial migration creating all tables, enums, and indexes.
- Add a `created_at`/`updated_at` mixin applied consistently via a `TimestampMixin`.

## Architecture Rules
- ORM models live only in `infrastructure/persistence/models/` — domain entities (Phase 3) remain plain Python dataclasses/Pydantic models, separate from ORM models, with explicit mapper functions in the repository implementations (no leaking ORM objects into `domain`/`application`).

## Coding Rules
- Full type hints on all models; use SQLAlchemy 2.0 `Mapped[...]` typing throughout.
- All enums defined as Python `enum.Enum` and mapped via SQLAlchemy `Enum` type, not raw strings.
- No raw SQL strings in application code — use SQLAlchemy Core/ORM expressions.

## Folder Scope
- `backend/src/app/infrastructure/persistence/models/`
- `backend/alembic/`

## Files Allowed to Modify
- All files under folder scope, `backend/alembic.ini`, `backend/pyproject.toml` (add alembic if not present).

## Files Forbidden to Modify
- `backend/src/app/domain/`, `backend/src/app/application/`, `backend/src/app/interface/api/` (no endpoints in this phase).

## Implementation Details
- One model file per table/aggregate (e.g., `organization.py`, `user.py`, `repository.py`, `review_job.py`, `finding.py`, `rule.py`, `notification.py`, `audit_log.py`), each with clear relationship declarations (`relationship()` with explicit `back_populates`).
- Add a `backend/src/app/infrastructure/persistence/models/base.py` with `Base = DeclarativeBase` and shared mixins.
- Generate the initial Alembic migration via `alembic revision --autogenerate` and hand-verify it matches the intended schema exactly (no accidental drops/renames).
- Seed a `backend/scripts/seed_dev_data.py` script that inserts realistic, clearly-labeled **development-only** reference data (e.g., default `rule_sets` for supported languages) — this is reference/config data, not mock business data, and must be explicitly documented as dev/staging-only, never run in production migrations.

## Edge Cases
- Deleting an organization with existing repositories/review_jobs — verify FK `ON DELETE RESTRICT` behavior with a migration test.
- Enum value additions in the future — document the safe migration pattern (add-only, no reordering) in `docs/`.

## Security Requirements
- No PII (author email, full name) is stored beyond what's required for attribution; document data classification per column in `docs/architecture/data-classification.md`.
- Sensitive columns (e.g., encrypted GitHub tokens once added in Phase 8) are typed to support column-level encryption from the start (design the column, not the encryption logic yet).

## Performance Requirements
- All foreign keys are indexed.
- `findings` table indexed for the two dominant query patterns: "all findings for a review job" and "all open critical/high findings for an organization over time" (dashboard queries, Phase 13/15).

## Testing
- Migration test: `alembic upgrade head` then `alembic downgrade base` then `alembic upgrade head` again succeeds cleanly against a real test Postgres instance.
- Model-level tests verifying relationships load correctly (e.g., `review_job.findings` returns expected rows) using a real test DB session.

## Documentation
- `docs/architecture/database-schema.md` with an ER diagram (Mermaid `erDiagram`), table-by-table column descriptions, and indexing rationale.
- `docs/architecture/data-classification.md` per-column sensitivity classification (public/internal/confidential/restricted).

## Definition of Done
- `alembic upgrade head` succeeds against a clean database and creates the full schema.
- ER diagram matches the actual migration output.
- All model tests pass; mypy/ruff clean.

## Git Commit
feat(db): implement multi-tenant schema, SQLAlchemy models, and initial Alembic migration

## Branch Name
feature/phase-06-database-design

## PR Title
Phase 6: Database Design — Multi-Tenant Schema, ORM Models, and Migrations

## PR Description
This PR implements the full relational schema for the platform: organizations, users, repositories, review jobs, findings, rules/rule sets, notifications, and audit logs, with SQLAlchemy 2.0 typed declarative models and a verified reversible Alembic migration. Indexing is chosen deliberately for the platform's dominant read patterns (per-job findings, per-org trend queries). Data classification is documented per column. Reviewers should verify FK cascade/restrict behavior matches business rules and that the migration is cleanly reversible.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 7 — Authentication

## Act as
A Senior Backend Security Engineer specializing in OAuth2/OIDC and RBAC for multi-tenant SaaS.

## Objective
Implement full authentication and authorization: user login via GitHub OAuth, JWT-based session tokens, refresh-token rotation, and role-based access control (RBAC) enforced at the API layer, built on top of the Phase 6 schema.

## Business Requirements
- Users authenticate exclusively via "Sign in with GitHub" (OAuth2 Authorization Code flow) — no separate password system for v1.
- Roles (admin/reviewer/developer/viewer) from `organization_members` gate access to specific endpoints and data.

## Technical Requirements
- Implement `backend/src/app/application/services/auth_service.py`: `AuthenticateWithGithubOAuth`, `RefreshAccessToken`, `Logout` use cases.
- Implement `backend/src/app/infrastructure/external/github_oauth_client.py`: exchanges OAuth `code` for GitHub access token, fetches GitHub user profile via GitHub API.
- Implement JWT issuance (`access_token`, short-lived ~15 min; `refresh_token`, longer-lived, rotated on use, stored hashed in DB in a new `refresh_tokens` table via a Phase-6-style migration) using `python-jose` or `pyjwt` with RS256 (asymmetric) signing.
- Implement `backend/src/app/interface/api/routers/auth.py`: `GET /api/v1/auth/github/login` (redirect to GitHub), `GET /api/v1/auth/github/callback`, `POST /api/v1/auth/refresh`, `POST /api/v1/auth/logout`.
- Implement a FastAPI dependency `get_current_user()` that validates the JWT, loads the user + their `organization_members` roles, and injects a `CurrentUser` domain object into route handlers.
- Implement RBAC via a `require_role(*roles)` dependency factory usable per-route, and document the role matrix (which roles can access which endpoint categories) in `docs/`.

## Architecture Rules
- Auth business logic lives in `application/services/auth_service.py`; `infrastructure/external/github_oauth_client.py` is a pure adapter implementing a `domain`-defined `OAuthProviderPort` interface (so a second OAuth provider could be added later without touching the service).
- JWT signing keys are loaded from `Settings` (Phase 5), never hardcoded.

## Coding Rules
- Full type hints; all crypto/JWT operations wrapped in a small, well-tested `TokenService` class — no ad-hoc `jwt.encode` calls scattered across the codebase.
- No business logic in routers — routers only parse/validate input, call a use case, and shape the response.

## Folder Scope
- `backend/src/app/application/services/auth_service.py`
- `backend/src/app/domain/entities/user.py`, `backend/src/app/domain/ports/oauth_provider.py`
- `backend/src/app/infrastructure/external/github_oauth_client.py`
- `backend/src/app/infrastructure/security/token_service.py`
- `backend/src/app/interface/api/routers/auth.py`
- `backend/src/app/interface/api/dependencies/auth.py`
- New Alembic migration for `refresh_tokens` table.

## Files Allowed to Modify
- All files under folder scope, `backend/src/app/interface/api/main.py` (router registration), `.env.example`.

## Files Forbidden to Modify
- Existing Phase 6 model files (extend via new migration only, don't rewrite history).

## Implementation Details
- `refresh_tokens` table: `id`, `user_id` (FK), `token_hash`, `expires_at`, `revoked_at` (nullable), `created_at`. Store only a SHA-256 hash of the refresh token, never the raw token.
- On refresh, rotate: issue new access+refresh token pair, revoke the old refresh token record (set `revoked_at`), reject reuse of a revoked token and revoke the entire token family (breach detection).
- `CurrentUser` domain object includes `user_id`, `email`, `organization_roles: dict[UUID, Role]`.
- Store the GitHub OAuth `state` parameter server-side (Redis, short TTL) to prevent CSRF on the callback.

## Edge Cases
- User revokes GitHub App/OAuth authorization externally — next refresh attempt must fail gracefully with a clear re-auth-required error, not a 500.
- Refresh token reuse (stolen token) — must revoke the whole token family and force re-login.
- User belongs to zero organizations post-login — must return a clear "no organization access" state, not a crash.

## Security Requirements
- Access tokens are short-lived; refresh tokens are rotated and hashed at rest.
- All auth endpoints rate-limited (design hook now, full implementation may reuse Phase 20/29 infra) to mitigate brute-force/callback abuse.
- CSRF protection via `state` parameter validation on OAuth callback.
- All auth failures logged (without leaking token values) with enough context for security audit (Phase 29).

## Performance Requirements
- `get_current_user()` dependency must not issue more than 2 DB queries per request (user + roles), and results cached per-request (not cross-request) to avoid duplicate queries within one handler chain.

## Testing
- Unit tests for `TokenService` (issue/validate/expire/rotate).
- Unit tests for `AuthenticateWithGithubOAuth` use case using a fake `OAuthProviderPort`.
- Integration tests for the full `/auth/github/callback` → JWT issuance flow using a mocked GitHub OAuth HTTP layer (`respx`/`httpx` mock transport) — no real GitHub calls in tests.
- Integration test for refresh-token rotation and reuse-detection/revocation.
- Integration test for `require_role` dependency denying a viewer access to an admin-only route (403).

## Documentation
- `docs/architecture/authentication.md`: OAuth flow diagram (Mermaid sequence), JWT claims schema, refresh rotation policy, role matrix table.
- Update `.env.example` with `JWT_PRIVATE_KEY`, `JWT_PUBLIC_KEY`, `GITHUB_OAUTH_CLIENT_ID`, `GITHUB_OAUTH_CLIENT_SECRET`, `GITHUB_OAUTH_REDIRECT_URI`.

## Definition of Done
- Full OAuth login flow works end-to-end against GitHub in a manual smoke test (documented steps provided).
- All auth unit/integration tests pass; mypy/ruff clean.
- Role matrix documented and enforced on at least one protected sample route added for verification.

## Git Commit
feat(auth): implement GitHub OAuth2 login, JWT access/refresh tokens with rotation, and RBAC

## Branch Name
feature/phase-07-authentication

## PR Title
Phase 7: Authentication — GitHub OAuth2, JWT Sessions, and Role-Based Access Control

## PR Description
This PR implements the platform's authentication and authorization layer: GitHub OAuth2 login, RS256-signed short-lived access tokens paired with rotated/hashed refresh tokens (with reuse/breach detection), and RBAC enforced via a `require_role` dependency mapped to the `organization_members` role model from Phase 6. All GitHub calls are abstracted behind an `OAuthProviderPort` for future provider flexibility. Reviewers should verify token rotation, reuse-detection revocation, and role enforcement via the included integration tests.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 8 — GitHub Integration

## Act as
A Senior Backend Engineer specializing in GitHub Apps, Webhooks, and REST/GraphQL API integration.

## Objective
Implement the GitHub App integration layer: installation flow, webhook receiver with signature verification, and a GitHub API client (installation-token based) used to fetch repository metadata, pull requests, diffs, and post review comments back to GitHub.

## Business Requirements
- Organizations install the platform as a GitHub App on selected repositories.
- The platform must react to `pull_request` (opened/synchronize) and `push` webhook events to trigger review jobs.
- The platform must be able to post review results back as GitHub PR comments/check runs.

## Technical Requirements
- Implement `backend/src/app/domain/ports/scm_provider.py`: a `ScmProviderPort` interface (`get_repository`, `get_pull_request_diff`, `list_changed_files`, `post_review_comment`, `create_check_run`, `update_check_run`).
- Implement `backend/src/app/infrastructure/external/github/github_app_client.py`: JWT-based GitHub App authentication (app-level JWT signed with the App's private key), installation-token exchange/caching (tokens cached with expiry, refreshed just-in-time), implementing `ScmProviderPort` via GitHub REST + GraphQL (`httpx` async client).
- Implement `backend/src/app/interface/api/routers/webhooks.py`: `POST /api/v1/webhooks/github` — verifies `X-Hub-Signature-256` HMAC using the webhook secret, parses event type, and enqueues a domain event (Celery task, stubbed here, fully wired in Phase 16) rather than processing synchronously.
- Implement `backend/src/app/application/services/github_installation_service.py`: handles `installation` and `installation_repositories` webhook events to create/update `repositories` rows (Phase 6 schema) scoped to the correct organization.
- Add a `repositories.github_installation_id`, `repositories.github_repo_id` columns via new Alembic migration if not already present from Phase 6.

## Architecture Rules
- All GitHub-specific logic stays inside `infrastructure/external/github/`; `application` services depend only on `ScmProviderPort`.
- Webhook router does no business logic beyond signature verification, payload parsing, and dispatch — actual processing happens in application services/workers.

## Coding Rules
- Full type hints; GitHub webhook payloads parsed into typed Pydantic models (`GithubPullRequestEvent`, `GithubPushEvent`, `GithubInstallationEvent`) — never raw `dict` access with string keys in business logic.
- Installation token cache implemented as an injectable, testable component (not a bare module-level dict without an interface).

## Folder Scope
- `backend/src/app/domain/ports/scm_provider.py`
- `backend/src/app/infrastructure/external/github/`
- `backend/src/app/application/services/github_installation_service.py`
- `backend/src/app/interface/api/routers/webhooks.py`
- New Alembic migration.

## Files Allowed to Modify
- All files under folder scope, `.env.example`, `backend/src/app/interface/api/main.py`.

## Files Forbidden to Modify
- Phase 6/7 core files (extend via migration/new modules only).

## Implementation Details
- Webhook signature verification: constant-time comparison (`hmac.compare_digest`) of computed vs. received signature; reject with 401 on mismatch, log the rejection (without payload body) for security monitoring.
- Idempotency: store `github_delivery_id` (from `X-GitHub-Delivery` header) in a small `webhook_deliveries` table with a unique constraint; duplicate deliveries are acknowledged (200) but not reprocessed.
- Installation token cache: in-memory + Redis-backed cache keyed by `installation_id`, TTL slightly less than GitHub's token expiry (1 hour), refreshed proactively.
- `post_review_comment` posts inline PR review comments via GitHub's "Create a review" API (batched single review, not one comment per finding, to avoid rate-limit storms).

## Edge Cases
- GitHub API rate limiting (403 with `X-RateLimit-Remaining: 0`) — client must read `Retry-After`/reset headers and surface a typed `RateLimitedError` for the caller (worker, Phase 16) to handle with backoff.
- Large diffs (>GitHub's diff size cutoff) — client falls back to fetching full file contents for changed files instead of relying solely on the unified diff.
- App uninstalled while a review job is in-flight — job must fail gracefully with a clear `installation_revoked` status, not crash the worker.
- Duplicate webhook delivery — verified idempotent via `webhook_deliveries` unique constraint.

## Security Requirements
- Webhook secret and GitHub App private key sourced from `Settings`/secrets manager, never committed.
- HMAC signature verification is mandatory and fails closed (any error in verification = reject).
- Installation tokens are never logged or persisted in plaintext; only cached in memory/Redis with short TTL.

## Performance Requirements
- Installation token exchange is cached to avoid re-authenticating on every GitHub API call (target: at most 1 token exchange per installation per hour under normal load).
- Webhook endpoint responds in under 300ms (verification + enqueue only, no synchronous processing).

## Testing
- Unit tests for HMAC signature verification (valid, invalid, missing header).
- Unit tests for installation token caching (cache hit, expiry-triggered refresh).
- Integration tests for webhook idempotency (same `X-GitHub-Delivery` twice → processed once).
- Integration tests for `GithubAppClient` methods using `respx`-mocked GitHub API responses (success, 403 rate-limited, 404 not found) — no real network calls in tests.

## Documentation
- `docs/architecture/github-integration.md`: GitHub App permission scopes required (table), webhook event handling flow (Mermaid), installation token lifecycle diagram, rate-limit handling strategy.
- Update `.env.example` with `GITHUB_APP_ID`, `GITHUB_APP_PRIVATE_KEY_PATH`, `GITHUB_WEBHOOK_SECRET`.

## Definition of Done
- Webhook endpoint correctly verifies signatures and is idempotent, verified by tests.
- `GithubAppClient` correctly authenticates and calls the GitHub API against mocked responses for all listed methods.
- All new code covered by unit/integration tests; mypy/ruff clean.

## Git Commit
feat(github): implement GitHub App auth, webhook receiver with idempotency, and SCM provider client

## Branch Name
feature/phase-08-github-integration

## PR Title
Phase 8: GitHub Integration — App Auth, Webhooks, and SCM Provider Client

## PR Description
This PR implements the GitHub App integration: JWT-based App authentication with cached, just-in-time installation tokens; a signature-verified, idempotent webhook receiver for `pull_request`/`push`/`installation` events; and a full `ScmProviderPort` implementation for fetching PR diffs/changed files and posting review comments/check runs back to GitHub. All GitHub-specific concerns are isolated behind the port interface. Reviewers should verify HMAC verification cannot be bypassed and that rate-limit/installation-revoked edge cases fail gracefully rather than crashing.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 9 — Repository Scanner

## Act as
A Senior Backend Engineer specializing in source-code processing pipelines and Git internals.

## Objective
Implement the Repository Scanner: clones/updates repositories into isolated workspaces, enumerates changed files (for PR jobs) or all files (for full scans), detects languages, and produces a normalized `ScanTarget` manifest consumed by the Static Analysis Engine (Phase 10) and AI Review Engine (Phase 11).

## Business Requirements
- Must support both incremental (PR diff) and full-repository scans per FR from Phase 1.
- Must handle monorepos and multiple programming languages within a single repository.

## Technical Requirements
- Implement `backend/src/app/domain/entities/scan_target.py`: value objects `ScanTarget` (file_path, language, content_ref, is_changed, diff_hunks).
- Implement `backend/src/app/domain/ports/repository_fetcher.py`: `RepositoryFetcherPort` (`clone_or_update`, `get_changed_files`, `list_all_files`, `read_file`).
- Implement `backend/src/app/infrastructure/external/git/git_repository_fetcher.py`: shallow-clones (`git clone --depth`) into an isolated, per-job temp workspace (`/tmp/scans/{job_id}/`), using the GitHub installation token (Phase 8) for auth over HTTPS, with automatic cleanup after the job completes (or fails).
- Implement `backend/src/app/infrastructure/scanning/language_detector.py`: detects language per file via extension + shebang/heuristics (wrap a well-established library such as `linguist`-style extension mapping; implement the mapping table directly in code, not via an external network call).
- Implement `backend/src/app/application/services/scan_service.py`: `PrepareScanTarget` use case — orchestrates fetch + changed-file detection + language detection + file-count/size guardrails, persists a `scan_manifest` (JSON) linked to the `review_jobs` row.
- Implement size/safety guardrails: max repo size, max file count, max individual file size, skip binary files and vendored/generated paths (`node_modules`, `vendor`, `dist`, `*.min.js`, via a configurable ignore-pattern list similar to `.gitignore` semantics).

## Architecture Rules
- Filesystem/Git operations are entirely isolated in `infrastructure/external/git/`; `application/services/scan_service.py` depends only on `RepositoryFetcherPort`.
- Workspaces are strictly per-job and never shared across concurrent jobs (avoid path collisions with `job_id`-namespaced directories).

## Coding Rules
- All subprocess/git calls wrapped with explicit timeouts and captured stderr/stdout for logging — never a bare `subprocess.run` without timeout.
- Full type hints; guardrail limits are configuration-driven (`Settings`), not hardcoded magic numbers.

## Folder Scope
- `backend/src/app/domain/entities/scan_target.py`
- `backend/src/app/domain/ports/repository_fetcher.py`
- `backend/src/app/infrastructure/external/git/`
- `backend/src/app/infrastructure/scanning/language_detector.py`
- `backend/src/app/application/services/scan_service.py`
- New Alembic migration for `scan_manifests` (or JSONB column on `review_jobs`).

## Files Allowed to Modify
- All files under folder scope, `.env.example`.

## Files Forbidden to Modify
- Phase 6/7/8 core files.

## Implementation Details
- Clone via HTTPS using `x-access-token:{installation_token}@github.com/...` — token is never logged (redact in any error message/log line via the Phase 5 log redaction processor, extended to cover this pattern).
- Changed-file detection for PRs uses `git diff --name-status base_sha...head_sha`; full scans use `git ls-files` filtered by ignore patterns.
- Workspace cleanup happens in a `finally` block (or Celery task `on_success`/`on_failure` hook, wired fully in Phase 16) guaranteeing no orphaned temp directories, plus a scheduled janitor check for stale workspaces older than N hours as a safety net.
- Ignore-pattern list stored as versioned config (`backend/config/scan_ignore_patterns.yaml`) so it can be tuned without code changes.

## Edge Cases
- Force-pushed branches changing history mid-scan — detect via SHA mismatch and fail the job with a clear `stale_reference` error rather than scanning wrong content.
- Submodules — documented as out-of-scope for v1, detected and explicitly skipped with a logged notice (not silently ignored without trace).
- Extremely large monorepo exceeding guardrails — job fails fast with a clear `repository_too_large` error including the measured size vs. limit, rather than hanging or OOM-ing.

## Security Requirements
- Cloned workspaces are created with restrictive permissions and deleted securely (no leaving decrypted source code around after job completion).
- Installation tokens used for cloning are never persisted to disk (only used in-memory for the URL, immediately after clone the credential helper cache is cleared).

## Performance Requirements
- Shallow clone (`--depth=1` for full scans of default branch tip; sufficient depth to reach `base_sha` for PR diffs) to minimize I/O and network time.
- Guardrail limits documented per Phase 2 capacity tiers (Small/Medium/Large repo).

## Testing
- Unit tests for `language_detector` covering common extensions and edge cases (no extension, shebang-based detection).
- Unit tests for ignore-pattern matching logic.
- Integration tests for `GitRepositoryFetcher` against a real local Git repository fixture (created in the test itself, no external network dependency) covering clone, changed-file diff, and cleanup-on-failure.
- Integration test verifying guardrail rejection (oversized repo fixture) produces the correct typed error and no partial workspace is left behind.

## Documentation
- `docs/architecture/repository-scanner.md`: workspace lifecycle diagram, guardrail limits table, ignore-pattern file format documentation.

## Definition of Done
- Both PR-diff and full-scan paths correctly produce a `ScanTarget` manifest against real Git fixtures in tests.
- No orphaned temp directories after test suite runs (verified by a test assertion checking the temp root is empty post-run).
- mypy/ruff clean; all new tests pass.

## Git Commit
feat(scanner): implement repository fetching, language detection, and scan manifest generation

## Branch Name
feature/phase-09-repository-scanner

## PR Title
Phase 9: Repository Scanner — Git Fetching, Language Detection, and Scan Manifests

## PR Description
This PR implements the Repository Scanner: isolated per-job Git workspaces, changed-file detection for PR-triggered scans and full-tree enumeration for scheduled scans, language detection, and configurable size/ignore-pattern guardrails, producing a normalized scan manifest consumed by later static-analysis and AI-review phases. All filesystem/Git operations are isolated behind a `RepositoryFetcherPort`. Reviewers should verify workspace cleanup is guaranteed on both success and failure paths and that oversized-repo guardrails fail fast with clear errors.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 10 — Static Analysis Engine

## Act as
A Senior Backend Engineer specializing in static analysis tooling integration (linters, SAST, dependency scanners).

## Objective
Implement the Static Analysis Engine: a pluggable runner that executes real static-analysis tools (per language) against the Phase 9 scan manifest and normalizes their output into the platform's `Finding` domain model.

## Business Requirements
- Must run real, industry-standard static analysis tools — no fabricated/mocked findings.
- Must support multiple languages with a pluggable adapter per tool/language.

## Technical Requirements
- Implement `backend/src/app/domain/ports/static_analyzer.py`: `StaticAnalyzerPort` (`supports(language) -> bool`, `analyze(scan_target_batch) -> list[Finding]`).
- Implement concrete adapters under `backend/src/app/infrastructure/analysis/`: `ruff_adapter.py` (Python — lint + basic security via `ruff` and `bandit`), `eslint_adapter.py` (JS/TS — via `eslint` with a security-focused config), `semgrep_adapter.py` (multi-language SAST — via `semgrep` with the `p/security-audit` and `p/owasp-top-ten` public rule packs).
- Implement `backend/src/app/application/services/static_analysis_service.py`: `RunStaticAnalysis` use case — selects applicable analyzers per language present in the scan manifest, runs them (in parallel where safe), normalizes raw tool output (JSON) into `Finding` domain entities, persists via `FindingRepository` (Repository Pattern).
- Each adapter invokes the real CLI tool as a subprocess against the cloned workspace (from Phase 9), parses its native JSON output format, and maps tool-specific severity to the platform's normalized `Severity` enum via an explicit, documented mapping table per tool.

## Architecture Rules
- Each tool adapter implements `StaticAnalyzerPort` independently — adding a new tool means adding one new adapter file plus a registration entry, with zero changes to `application/services/static_analysis_service.py`.
- Adapters never write directly to the database — they return domain `Finding` objects; persistence goes through `FindingRepository` in the application service.

## Coding Rules
- Full type hints; raw tool subprocess output is parsed via typed Pydantic models representing each tool's actual JSON schema before mapping to the domain `Finding` — no untyped `dict` traversal in business logic.
- Subprocess calls have explicit timeouts and captured output; tool crashes/non-zero-with-findings vs. non-zero-with-error are distinguished correctly (most linters exit non-zero when findings exist — this must not be misinterpreted as a tool failure).

## Folder Scope
- `backend/src/app/domain/ports/static_analyzer.py`
- `backend/src/app/domain/entities/finding.py`
- `backend/src/app/infrastructure/analysis/`
- `backend/src/app/application/services/static_analysis_service.py`
- `backend/src/app/infrastructure/persistence/repositories/finding_repository.py`

## Files Allowed to Modify
- All files under folder scope, `backend/pyproject.toml` (add `bandit`, note `ruff`/`semgrep`/`eslint` as required system/dev tools documented in setup), `docs/`.

## Files Forbidden to Modify
- Phase 6/9 core files (extend, don't rewrite).

## Implementation Details
- `ruff_adapter.py`: runs `ruff check --output-format=json <path>` and `bandit -f json -r <path>`, merges results.
- `eslint_adapter.py`: runs `eslint --format json` using a bundled security-oriented `.eslintrc` shipped with the platform (`backend/config/eslint-security.json`), assuming Node.js is available in the execution environment (documented as an infra requirement, containerized in Phase 24).
- `semgrep_adapter.py`: runs `semgrep --config p/security-audit --config p/owasp-top-ten --json`, used as the multi-language fallback for languages without a dedicated linter adapter.
- Severity mapping table (documented explicitly, e.g., Bandit `HIGH`→`critical`/`high` depending on confidence, ESLint `2`→`high`, `1`→`medium`, Semgrep `ERROR`→`high`, `WARNING`→`medium`, `INFO`→`low`).
- `RunStaticAnalysis` batches files per language, runs each applicable adapter concurrently (`asyncio.gather` over subprocess-wrapping async calls), and continues even if one adapter fails (partial-success is recorded, not an all-or-nothing failure).

## Edge Cases
- Tool binary not installed/misconfigured — adapter raises a typed `AnalyzerUnavailableError`, service logs and skips that adapter rather than failing the whole job.
- Tool timeout on pathologically large files — enforce a per-file/per-batch timeout and record a `finding` of type "analysis_incomplete" for the affected files rather than silently dropping them.
- Zero findings (clean code) — must be represented as a real empty result, not confused with an analyzer failure.

## Security Requirements
- Static analysis subprocesses run with no network access where the tool supports offline mode (semgrep rule packs pre-fetched/cached, not re-downloaded per job in production — document the caching strategy).
- Tool output (which may contain source-code snippets) is treated as confidential per the Phase 6 data classification doc.

## Performance Requirements
- Analyzers run concurrently per language/tool combination, respecting a configurable max-parallelism setting to avoid resource exhaustion under concurrent review jobs.
- Batch files to avoid one-process-per-file overhead where the tool supports directory/glob input.

## Testing
- Unit tests for each severity-mapping function with real sample tool-output fixtures (recorded real JSON output from running each tool against a small fixture repo — not hand-typed fake JSON pretending to be tool output).
- Integration tests running the real CLI tools (ruff/bandit/eslint/semgrep, installed in the test environment) against small fixture repositories with known, intentionally-introduced issues, asserting the expected findings are detected.
- Test for `AnalyzerUnavailableError` handling (simulate missing binary via `PATH` manipulation in the test).

## Documentation
- `docs/architecture/static-analysis-engine.md`: adapter architecture diagram, per-tool severity mapping tables, list of supported languages/tools, instructions for adding a new adapter.
- Document required system dependencies (Node.js for ESLint, Python for ruff/bandit/semgrep) in `README.md` prerequisites.

## Definition of Done
- All three adapters run successfully against real fixture repositories with expected findings detected and correctly normalized/persisted.
- Adding a hypothetical fourth adapter requires no changes to `static_analysis_service.py` (verified by the documented extension guide).
- mypy/ruff clean; all tests pass.

## Git Commit
feat(static-analysis): implement pluggable static analyzer adapters (ruff, bandit, eslint, semgrep) and normalization pipeline

## Branch Name
feature/phase-10-static-analysis-engine

## PR Title
Phase 10: Static Analysis Engine — Pluggable Multi-Tool SAST Pipeline

## PR Description
This PR implements the Static Analysis Engine: a `StaticAnalyzerPort`-based pluggable adapter system wrapping real ruff, bandit, eslint, and semgrep CLI tools, with per-tool severity normalization into the platform's `Finding` domain model and partial-failure-tolerant orchestration in `RunStaticAnalysis`. All tool output used in tests is captured from real tool runs against fixture repositories, not hand-authored fake JSON. Reviewers should verify severity mappings against each tool's actual documentation and confirm graceful degradation when a tool binary is unavailable.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 11 — AI Review Engine

## Act as
A Senior AI/Backend Engineer specializing in LLM-powered code review pipelines using the Anthropic Claude API.

## Objective
Implement the AI Review Engine: sends changed-code context (plus relevant static-analysis findings) to the Claude API via a pluggable `AiReviewProviderPort`, parses structured review output, and persists it as `Finding` records with `source=ai_review`.

## Business Requirements
- AI reviews must be grounded in actual diff/file content — never fabricated or hallucinated file paths/line numbers accepted without validation against the real scan target.
- Must support "review this PR diff" and "review this full file" modes.

## Technical Requirements
- Implement `backend/src/app/domain/ports/ai_review_provider.py`: `AiReviewProviderPort` (`review_diff(context) -> list[AiFinding]`, `review_file(context) -> list[AiFinding]`).
- Implement `backend/src/app/infrastructure/external/ai/anthropic_review_client.py`: real integration with the Anthropic Python SDK (`claude-sonnet-4-6` or the project's configured model via `Settings`), constructing a structured prompt requiring JSON-only output matching a documented schema (file, line_start, line_end, severity, category, message, suggested_fix, confidence).
- Implement `backend/src/app/application/services/ai_review_service.py`: `RunAiReview` use case — builds context (diff hunks + surrounding lines + relevant static-analysis findings as supporting signal), calls the provider port, validates returned findings against the actual scan target (file exists, line numbers within file bounds) rejecting/flagging any finding that references non-existent files/lines, persists valid findings via `FindingRepository`.
- Implement prompt templates under `backend/src/app/infrastructure/external/ai/prompts/` as versioned, testable template files (not inline f-strings scattered in the client) — e.g., `diff_review_prompt.py` with a documented, unit-testable render function.
- Implement response parsing with strict JSON-schema validation (Pydantic model for the expected AI output); on malformed output, retry once with a corrective follow-up message, then fail that batch gracefully (partial results preserved) rather than crashing the job.

## Architecture Rules
- All Anthropic-SDK-specific code isolated in `infrastructure/external/ai/`; `application/services/ai_review_service.py` depends only on `AiReviewProviderPort`, enabling a future second provider (Phase 3 ADR-0003) without touching the service.
- Prompt templates are pure functions (context in, string out) — independently unit-testable without any network call.

## Coding Rules
- Full type hints; AI responses parsed via Pydantic models with `model_validate_json`, never `eval`/manual string parsing of JSON-ish text.
- No secrets (API keys) ever included in prompts or logged; log only metadata (token counts, latency, model name), never full prompt/response bodies at INFO level (DEBUG only, and only in non-production environments per the redaction policy).

## Folder Scope
- `backend/src/app/domain/ports/ai_review_provider.py`
- `backend/src/app/domain/entities/ai_finding.py`
- `backend/src/app/infrastructure/external/ai/`
- `backend/src/app/application/services/ai_review_service.py`

## Files Allowed to Modify
- All files under folder scope, `backend/pyproject.toml` (add `anthropic` SDK dependency), `.env.example`, `docs/`.

## Files Forbidden to Modify
- Phase 6/9/10 core files (consume, don't rewrite).

## Implementation Details
- Context builder includes: file path, language, the diff hunk with surrounding context lines (configurable window, e.g., ±10 lines), and a condensed list of relevant static-analysis findings for the same file (so the AI can add reasoning/context rather than just re-detecting what a linter already caught).
- Prompt explicitly instructs the model to only report issues it can point to a specific line for, to respond in strict JSON matching the schema, and to assign a `confidence` (0–1) and `category` (bug/security/performance/maintainability/style).
- Post-validation: any AI finding whose `file_path`/`line_start`/`line_end` doesn't correspond to real content in the current `ScanTarget` is discarded and logged as an "invalid_ai_finding" metric (not silently dropped without trace, and not persisted as a real finding).
- Deduplicate AI findings that substantially overlap an existing static-analysis finding on the same file/line range (cross-reference, don't just concatenate) — link them via a `related_finding_id` rather than duplicating.
- Implement retry/backoff for transient Anthropic API errors (rate limit/5xx) using `tenacity` or equivalent, with a max retry count and jittered backoff, respecting `Retry-After` when present.

## Edge Cases
- Model returns valid JSON but empty findings (clean file) — represented as a genuine empty success, not an error.
- Model returns findings for a file that isn't part of the current scan target (e.g., an unchanged file it hallucinated about) — rejected by post-validation.
- Extremely large diffs exceeding the model's context window — context builder chunks the diff into multiple review calls per file/hunk group rather than truncating silently, and results are merged.
- Anthropic API outage — job fails with a clear `ai_review_unavailable` status; static-analysis findings from Phase 10 are still preserved and reported (partial success, not total failure).

## Security Requirements
- Anthropic API key sourced from `Settings`/secrets manager only.
- Source code sent to the AI provider is documented explicitly in `docs/architecture/ai-review-engine.md` as a data-flow/compliance consideration (what leaves the platform's infrastructure boundary and to which third party).

## Performance Requirements
- Concurrent AI review calls are rate-limited/queued to respect Anthropic API rate limits (configurable max concurrent calls per organization and globally).
- Token usage per review job is tracked and persisted (for cost visibility, feeding Phase 15 analytics).

## Testing
- Unit tests for prompt template rendering (given a context, exact expected prompt string/structure) — no network call.
- Unit tests for response-schema validation (valid JSON, malformed JSON triggering retry, JSON with out-of-bounds line numbers triggering rejection).
- Integration tests for `RunAiReview` using a fake `AiReviewProviderPort` implementation that returns deterministic, realistic findings (to test the use case's validation/dedup/persistence logic without any real API calls or cost).
- A small number of clearly-labeled "live" tests (skipped by default, opt-in via env flag) that call the real Anthropic API against a tiny fixture diff, for manual verification only — never part of the default CI-run suite in a way that costs money on every commit (full CI wiring decision documented for Phase 26).

## Documentation
- `docs/architecture/ai-review-engine.md`: prompt schema documentation, context-window chunking strategy, validation/dedup rules, data-flow/compliance note on sending source code to Anthropic, retry/backoff policy.

## Definition of Done
- `RunAiReview` correctly validates, deduplicates, and persists findings against fake-provider fixtures in tests.
- Invalid/hallucinated file-line references are provably rejected by a test.
- mypy/ruff clean; unit/integration tests pass without requiring live API access.

## Git Commit
feat(ai-review): implement Anthropic-backed AI review engine with prompt templates, response validation, and dedup

## Branch Name
feature/phase-11-ai-review-engine

## PR Title
Phase 11: AI Review Engine — Claude-Powered Code Review with Grounded Validation

## PR Description
This PR implements the AI Review Engine: a pluggable `AiReviewProviderPort` backed by the Anthropic Claude API, versioned/testable prompt templates, strict JSON-schema-validated response parsing with a corrective retry on malformed output, and a validation layer that rejects any AI finding not grounded in the actual scan target (hallucination guard). AI findings are deduplicated against overlapping static-analysis findings rather than duplicated. Reviewers should verify the hallucination-rejection test and confirm no source code or API keys are logged at INFO level.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 12 — Report Generator

## Act as
A Senior Backend Engineer specializing in reporting pipelines and structured document generation.

## Objective
Implement the Report Generator: aggregates all findings (static + AI) for a completed review job into a normalized report (JSON, persisted) and human-readable renderings (Markdown for PR comments, HTML/PDF for downloadable reports).

## Business Requirements
- Reports must be machine-readable (for the Dashboard API, Phase 13) and human-readable (for PR comments and exportable audit reports) per Phase 1 FR.
- Every reported finding must be traceable to its origin (tool name/AI model, commit SHA, file, line).

## Technical Requirements
- Implement `backend/src/app/application/services/report_service.py`: `GenerateReviewReport` use case — loads all `Finding` rows for a `review_job`, computes summary statistics (counts by severity/category/source, new vs. pre-existing findings if a baseline exists), and persists a `reports` row (Phase-6-style migration: `report_id`, `review_job_id`, `summary_json`, `generated_at`).
- Implement `backend/src/app/infrastructure/reporting/markdown_renderer.py`: renders a concise Markdown summary suitable for posting as a GitHub PR review comment (via the Phase 8 `ScmProviderPort.post_review_comment`), grouped by severity, capped at a configurable max findings shown inline with a "+N more, see full report" link.
- Implement `backend/src/app/infrastructure/reporting/html_renderer.py` and `pdf_renderer.py`: full downloadable report (HTML template via Jinja2, PDF via `weasyprint` or equivalent), including charts-ready data tables (visual charts themselves are Phase 15's frontend concern; this phase renders structured findings tables + summary stats).
- Add `GET /api/v1/reports/{report_id}` and `GET /api/v1/reports/{report_id}/download?format=pdf|html` endpoints (thin routers calling the report service — full Dashboard API surface is Phase 13, but the report retrieval endpoints belong here as they're intrinsic to report generation).

## Architecture Rules
- Renderers are pure functions/classes taking a `ReviewReport` domain object and producing bytes/strings — no DB access inside renderers; the application service assembles the domain object first.
- Renderer selection uses a simple strategy/factory pattern (`ReportRendererFactory`) so adding a new export format (e.g., SARIF) requires only a new renderer class.

## Coding Rules
- Full type hints; Jinja2 templates stored as real `.html.j2` files under `backend/src/app/infrastructure/reporting/templates/`, not inline strings.
- No business/aggregation logic inside templates — templates only format already-computed data.

## Folder Scope
- `backend/src/app/application/services/report_service.py`
- `backend/src/app/domain/entities/report.py`
- `backend/src/app/infrastructure/reporting/`
- `backend/src/app/interface/api/routers/reports.py`
- New Alembic migration for `reports` table.

## Files Allowed to Modify
- All files under folder scope, `backend/pyproject.toml` (add `jinja2`, `weasyprint`), `.env.example`.

## Files Forbidden to Modify
- Phase 6/8/10/11 core files (consume, don't rewrite).

## Implementation Details
- Summary statistics: total findings, breakdown by severity (critical/high/medium/low/info), breakdown by source (static_analysis/ai_review), breakdown by category, "new" vs. "pre-existing" (compare against the most recent prior completed review job for the same repository/branch if one exists).
- Markdown PR comment template includes a clear header (job status, commit SHA, timestamp), a severity-ordered findings table (file, line, severity, message, truncated), and a footer link to the full downloadable report.
- SARIF export noted as a documented future extension point (do not implement in this phase — YAGNI — but the factory pattern must make it a same-shape addition later).
- PDF/HTML report includes a title page (repo, commit, branch, generated timestamp, organization), summary section, and a full findings appendix table.

## Edge Cases
- Zero findings — report must render a clear "no issues found" state, not an empty/broken table.
- Extremely large finding counts (10,000+) — HTML/PDF renderer paginates or truncates the appendix with a note, rather than producing an unusably large file or timing out.
- Missing baseline for "new vs. pre-existing" comparison (first-ever scan) — all findings correctly reported as "new", no crash on missing prior job.

## Security Requirements
- Downloadable reports (PDF/HTML) respect organization/role access control (only members of the owning organization with sufficient role can download) — enforced via the Phase 7 `require_role`/`get_current_user` dependencies on the report endpoints.
- Report content escapes user-influenced strings (commit messages, finding messages) correctly in HTML/PDF templates to prevent template/HTML injection (Jinja2 autoescaping enabled and verified).

## Performance Requirements
- Report generation for a job with up to the Phase 2 "Large" tier finding-count target completes within the documented SLA (define and document a concrete number, e.g., under 5 seconds for aggregation, excluding PDF rendering which may run async).
- PDF rendering for large reports is offloaded to a background task (Celery, full wiring Phase 16) rather than blocking the request/response cycle.

## Testing
- Unit tests for summary-statistics computation (severity/category/source breakdowns, new-vs-pre-existing logic) using in-memory fake finding data.
- Unit tests for `MarkdownRenderer` output structure/truncation behavior.
- Integration tests for `GET /api/v1/reports/{report_id}` and the PDF/HTML download endpoints, including a 403 test for cross-organization access attempts.
- Snapshot test for HTML/PDF template rendering (verify no template errors, correct escaping of a maliciously-crafted finding message).

## Documentation
- `docs/architecture/report-generator.md`: report data model, renderer factory pattern, summary-statistics definitions (exact formulas for "new vs. pre-existing"), SARIF future-extension note.

## Definition of Done
- Reports generate correctly for zero-finding, small, and large fixture datasets.
- Cross-organization access to a report is provably denied by a test.
- mypy/ruff clean; all tests pass.

## Git Commit
feat(reports): implement review report aggregation, markdown/HTML/PDF renderers, and report retrieval endpoints

## Branch Name
feature/phase-12-report-generator

## PR Title
Phase 12: Report Generator — Aggregation, Multi-Format Rendering, and Access-Controlled Retrieval

## PR Description
This PR implements the Report Generator: aggregation of static-analysis and AI-review findings into a persisted report with severity/category/source/new-vs-pre-existing summary statistics, a Markdown renderer for GitHub PR comments, and HTML/PDF renderers for downloadable audit reports via a `ReportRendererFactory`. Report retrieval endpoints enforce organization/role-based access control from Phase 7. Reviewers should verify escaping/injection safety in HTML/PDF templates and correct behavior on zero-finding and very-large-finding-count reports.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 13 — Dashboard API

## Act as
A Senior Backend Engineer specializing in read-optimized API design for analytics dashboards.

## Objective
Implement the full Dashboard API surface: real, fully-functional REST endpoints backing organization/repository/trend views — no mock data, no placeholder responses.

## Business Requirements
- Dashboard must show: organization-level quality trends over time, per-repository current status, open findings by severity, review-job history, and reviewer/AI agreement metrics per Phase 1 FR.

## Technical Requirements
- Implement `backend/src/app/interface/api/routers/dashboard.py` with real endpoints:
  - `GET /api/v1/organizations/{org_id}/dashboard/summary` — current open findings by severity, active repos count, jobs run this period.
  - `GET /api/v1/organizations/{org_id}/dashboard/trends?from=&to=&granularity=day|week` — time-series of findings created/resolved.
  - `GET /api/v1/repositories/{repo_id}/dashboard` — repo-specific current status + recent job history.
  - `GET /api/v1/repositories/{repo_id}/jobs?status=&page=&page_size=` — paginated job history.
  - `GET /api/v1/findings?org_id=&repo_id=&severity=&status=&page=&page_size=` — paginated, filterable findings list.
- Implement corresponding application services/use cases (`application/services/dashboard_service.py`) that call repository-layer aggregate queries — no raw SQL in routers, no business logic in routers.
- Implement `backend/src/app/infrastructure/persistence/repositories/dashboard_repository.py` with efficient aggregate SQL (using SQLAlchemy Core aggregate functions: `func.count`, `func.date_trunc`, grouped/windowed queries) directly against the Phase 6 schema — real computed values from real data, never hardcoded sample numbers.
- All list endpoints implement cursor or offset pagination consistently (document the choice) plus filtering and sorting.

## Architecture Rules
- Dashboard read queries may use denormalized/aggregate SQL directly in the repository layer (this is an explicitly allowed exception to "no raw SQL" for read-heavy aggregate reporting, documented as such in the ADR) but must still go through a `DashboardRepository` interface, never inline in the router or service.
- All endpoints enforce organization-scoping via `require_role` + `get_current_user` (Phase 7) — a user can never query another organization's data, verified by tests.

## Coding Rules
- Full type hints; response models are explicit Pydantic schemas (`OrgDashboardSummaryResponse`, `TrendPointResponse`, etc.) — never returning raw ORM objects or ad-hoc dicts from routers.
- Pagination parameters validated (max page size enforced, e.g., 100) to prevent unbounded queries.

## Folder Scope
- `backend/src/app/interface/api/routers/dashboard.py`
- `backend/src/app/interface/api/schemas/dashboard.py`
- `backend/src/app/application/services/dashboard_service.py`
- `backend/src/app/infrastructure/persistence/repositories/dashboard_repository.py`

## Files Allowed to Modify
- All files under folder scope, `backend/src/app/interface/api/main.py` (router registration).

## Files Forbidden to Modify
- Phase 6/7 core files (query, don't rewrite schema here — schema changes if truly needed go through a proper new migration, justified explicitly).

## Implementation Details
- Trend granularity implemented via `date_trunc('day'|'week', created_at)` grouped aggregate queries with correct timezone handling (store/query in UTC, document timezone policy).
- "Reviewer/AI agreement" metric: percentage of AI findings that were marked `resolved`/`acknowledged` (accepted) vs. `false_positive` (rejected) by human reviewers over a period — computed from real `findings.status` transitions (requires a `finding_status_history` table or `updated_at`+`status` sufficient tracking; add via migration if not covered by Phase 6, decided and documented explicitly here, not silently skipped).
- All endpoints support `org_id` path/query scoping validated against the authenticated user's `organization_roles`.

## Edge Cases
- Organization with zero repositories/jobs — summary endpoint returns real zero-valued response, not an error.
- Date range with no data — trend endpoint returns an empty series (correctly shaped, e.g., zero-filled or genuinely empty per a documented convention), not a 500.
- Requesting another organization's dashboard — must return 403, verified by test.

## Security Requirements
- Strict organization-scoping on every query (tenant isolation) verified by an automated test that attempts cross-tenant access and asserts denial.
- Input validation on all filter/pagination parameters (reject invalid enums, negative page numbers, etc. with 422).

## Performance Requirements
- All aggregate queries indexed appropriately (reuse/extend Phase 6 indexes as needed, documented if a new index migration is added here).
- p95 response time target (per Phase 1/2 NFR) verified with a documented load-test note (full load testing is Phase 30, but the query design must not be naively O(n) over all findings without index support).

## Testing
- Integration tests for every endpoint covering: happy path with real seeded data, empty-data path, cross-tenant-denial path, pagination boundary (page_size limit enforcement), invalid filter (422).
- A dedicated test seeding a realistic multi-week dataset and asserting the trend endpoint's aggregation math is exactly correct (not just "returns 200").

## Documentation
- `docs/api/dashboard-api.md` (or OpenAPI-generated docs enhanced with descriptions) documenting every endpoint, query parameters, and response schema with examples using real (test-seeded) data shapes.

## Definition of Done
- All endpoints return real, correctly-computed data against a seeded test database — zero mock/hardcoded values anywhere in responses.
- Cross-tenant access denial proven by tests.
- mypy/ruff clean; all tests pass.

## Git Commit
feat(dashboard-api): implement organization/repository trend, summary, and findings endpoints with tenant isolation

## Branch Name
feature/phase-13-dashboard-api

## PR Title
Phase 13: Dashboard API — Real-Data Analytics Endpoints with Tenant Isolation

## PR Description
This PR implements the full Dashboard API: organization summary, time-series trends, per-repository status, paginated job history, and filterable findings endpoints, all backed by real aggregate SQL against the Phase 6 schema with strict organization-scoped tenant isolation. No endpoint returns mock, hardcoded, or placeholder data. Reviewers should verify the cross-tenant-denial tests and confirm trend aggregation math is validated against a known seeded dataset.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 14 — Frontend UI

## Act as
A Senior Frontend Engineer specializing in React/TypeScript enterprise dashboards.

## Objective
Implement the core frontend application shell and primary views (login, organization dashboard, repository detail, review job detail, findings list) consuming the real Phase 7/13 backend APIs — no mock data, no fake API responses.

## Business Requirements
- Users must be able to log in via GitHub, see their organizations, drill into repositories, review jobs, and individual findings, all reflecting real backend state.

## Technical Requirements
- Implement `frontend/src/app/` shell: routing (React Router), auth guard (redirect unauthenticated users to login), top-level layout (nav, org switcher).
- Implement `frontend/src/features/auth/`: login page ("Sign in with GitHub" → redirects to backend `/api/v1/auth/github/login`), auth callback handling, token storage strategy (httpOnly cookie preferred; if using local storage/memory, document the security trade-off explicitly and mitigate via short-lived access tokens from Phase 7).
- Implement `frontend/src/features/dashboard/`: organization summary view (cards for open findings by severity, active repos, jobs this period) consuming `GET /organizations/{org_id}/dashboard/summary`.
- Implement `frontend/src/features/repositories/`: repository list + detail view (recent jobs, current status) consuming Phase 13 endpoints.
- Implement `frontend/src/features/jobs/`: review job detail view (status, timeline, linked report) consuming Phase 12/13 endpoints.
- Implement `frontend/src/features/findings/`: filterable/paginated findings table (severity/status/source filters) consuming `GET /findings`.
- Implement `frontend/src/services/api-client.ts`: a typed API client (using generated types from the backend OpenAPI schema via `openapi-typescript`, or hand-written matching Pydantic schemas exactly) wrapping `fetch`/`axios` with auth-token attachment and centralized error handling.
- Use TanStack Query for all server-state fetching (loading/error/success states handled per query, with sensible `staleTime`/retry config) and Zustand only for genuine client-only UI state (e.g., sidebar collapsed).

## Architecture Rules
- Feature-folder structure per Phase 3 `frontend-architecture.md`: each feature owns its components, hooks, and API-query hooks; no cross-feature deep imports (only via each feature's `index.ts` barrel).
- No component makes a raw `fetch` call directly — all data access goes through `services/api-client.ts` + feature-specific query hooks (`useOrgDashboardSummary()`, etc.).

## Coding Rules
- Full TypeScript typing (no `any`), ESLint (airbnb-typescript) + Prettier clean.
- Components split into presentational (pure, props-in/UI-out) and container (data-fetching) components per the Phase 3 convention.
- Tailwind utility classes only from the design tokens established in the frontend-design skill's conventions where applicable — no ad-hoc inline styles for anything reusable.

## Folder Scope
- `frontend/src/app/`
- `frontend/src/features/auth/`, `frontend/src/features/dashboard/`, `frontend/src/features/repositories/`, `frontend/src/features/jobs/`, `frontend/src/features/findings/`
- `frontend/src/services/api-client.ts`
- `frontend/src/components/` (shared primitives: Button, Card, Table, Badge, Spinner, ErrorState, EmptyState)

## Files Allowed to Modify
- All files under folder scope, `frontend/package.json` (add router/query/http-client deps if not already present), `frontend/vite.config.ts` (proxy config for local dev against backend).

## Files Forbidden to Modify
- `backend/` (frontend-only phase; if an API gap is discovered, document it in `docs/` as a follow-up rather than silently adding backend code out of phase order).

## Implementation Details
- `api-client.ts` reads the backend base URL from a Vite env variable (`VITE_API_BASE_URL`), attaches the access token (from an auth store) to every request, and on a 401 response triggers the refresh-token flow (calling `/api/v1/auth/refresh`) once before failing.
- Every data-fetching view implements three explicit UI states: loading (skeleton/spinner), error (real error message + retry action), and empty (genuine "no data yet" state) — never a view that silently renders nothing on error.
- Findings table supports server-side pagination and filters reflected in the URL query string (shareable/bookmarkable views).
- Shared `<Badge>` component maps `Severity`/`Status` enums to consistent colors/labels defined once (not repeated inline per view).

## Edge Cases
- Access token expired mid-session — silent refresh via TanStack Query's retry + the api-client's 401-refresh-then-retry logic, transparent to the user unless refresh itself fails (then redirect to login).
- User has zero organizations — dashboard shows a clear "no organizations yet / install the GitHub App" call-to-action, not a blank/broken page.
- Network failure — error state with a retry button, not an unhandled promise rejection in the console.

## Security Requirements
- No secrets/tokens logged to the browser console.
- If access tokens are stored client-side (not httpOnly cookie), store only in memory (React context/Zustand, not `localStorage`) to reduce XSS token-theft risk, and document this decision explicitly.
- All rendered user-influenced content (finding messages, commit messages) is rendered via React's default escaping — no `dangerouslySetInnerHTML` anywhere.

## Performance Requirements
- Route-based code splitting (`React.lazy`) for each feature to keep initial bundle size reasonable.
- TanStack Query `staleTime`/caching configured to avoid redundant refetches on tab-switch for slow-changing dashboard data.

## Testing
- Component tests (Vitest + Testing Library) for each major view's three UI states (loading/error/empty/success) using MSW (Mock Service Worker) to intercept HTTP calls at the network layer with realistic response fixtures matching the real backend schema (this is test tooling, not "mock data" shipped in the product — it is explicitly test-only and must be confined to `*.test.tsx` files, never imported by production code paths).
- A routing/auth-guard test verifying unauthenticated users are redirected to login.

## Documentation
- `docs/frontend/ui-overview.md`: screen inventory, routing map, state-management conventions (what goes in TanStack Query vs. Zustand), and the API-client auth/refresh flow diagram.

## Definition of Done
- App runs against the real local backend (Phases 5–13) end-to-end: login → dashboard → repo detail → job detail → findings, all showing real data.
- All views handle loading/error/empty states explicitly, verified by tests.
- ESLint/Prettier/TypeScript checks pass with zero errors.

## Git Commit
feat(frontend): implement app shell, auth flow, and core dashboard/repository/job/findings views

## Branch Name
feature/phase-14-frontend-ui

## PR Title
Phase 14: Frontend UI — App Shell, Auth Flow, and Core Dashboard Views

## PR Description
This PR implements the core frontend application: routing and auth-guarded app shell, GitHub OAuth login flow with silent token refresh, and the organization dashboard, repository detail, review job detail, and findings list views, all consuming the real backend APIs from Phases 7 and 13 via a centralized typed API client. Every view explicitly handles loading, error, and empty states. Reviewers should verify no view silently fails and that MSW-based tests are confined to test files only.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 15 — Charts & Analytics

## Act as
A Senior Frontend Engineer specializing in data visualization for enterprise analytics products.

## Objective
Implement real, data-driven charts and analytics visualizations on top of the Phase 13 Dashboard API and Phase 14 frontend shell — trend charts, severity breakdowns, and AI-agreement metrics — with zero fabricated/sample data.

## Business Requirements
- Leadership and engineering teams must be able to see quality trends over time and severity distribution at a glance, per Phase 1 FR.

## Technical Requirements
- Implement `frontend/src/features/dashboard/components/TrendChart.tsx` (Recharts `LineChart`/`AreaChart`) consuming `GET /organizations/{org_id}/dashboard/trends`, with a UI control for date-range and granularity (day/week) that re-queries the real API (not client-side re-aggregation of fake data).
- Implement `frontend/src/features/dashboard/components/SeverityBreakdownChart.tsx` (Recharts `PieChart`/`BarChart`) consuming the summary endpoint's severity counts.
- Implement `frontend/src/features/dashboard/components/AiAgreementChart.tsx` visualizing the Phase 13 AI-agreement metric over time.
- Implement `frontend/src/features/repositories/components/RepoHealthSparkline.tsx` — a compact per-repository trend sparkline for the repository list view.
- All charts implement loading/error/empty states matching Phase 14's convention (a chart with zero data points renders an explicit "not enough data yet" state, not a broken/empty canvas).
- Implement CSV export ("Export data") for the trend and findings tables, generating the file client-side from the actual currently-loaded real query data.

## Architecture Rules
- Chart components are purely presentational (receive already-fetched, typed data as props); data-fetching stays in container components/query hooks per Phase 14 conventions.
- Color/severity mappings reuse the shared `<Badge>`/severity-color mapping introduced in Phase 14 — not redefined per chart.

## Coding Rules
- Full TypeScript typing for chart data shapes (no `any`); Recharts components configured with accessible labels/legends.
- No component performs client-side aggregation that duplicates backend logic (Phase 13 owns aggregation; frontend only renders what the API returns) — avoids the two layers silently disagreeing over time.

## Folder Scope
- `frontend/src/features/dashboard/components/`
- `frontend/src/features/repositories/components/RepoHealthSparkline.tsx`
- `frontend/src/lib/csv-export.ts`

## Files Allowed to Modify
- All files under folder scope, `frontend/package.json` (confirm recharts present).

## Files Forbidden to Modify
- `backend/` (this phase is frontend-only; if a needed aggregate isn't exposed by Phase 13, document the gap rather than adding backend code out of order).

## Implementation Details
- `TrendChart` supports toggling series (new findings / resolved findings / open findings) via a legend click, backed by real distinct series from the API response.
- `AiAgreementChart` clearly distinguishes "AI findings accepted" vs. "AI findings rejected as false positive" as two real series.
- CSV export includes a header row matching the visible/filtered columns exactly as currently displayed (respecting active filters), generated via a small pure utility function (`buildCsv(data, columns)`), unit-tested independent of any UI.

## Edge Cases
- Single data point in a trend range — chart renders a single marker instead of erroring on an unrenderable line.
- All-zero severity breakdown (no findings at all) — pie/bar chart shows an explicit empty state rather than a zero-area chart.
- Very large finding counts in CSV export — export is chunked/streamed if needed to avoid freezing the browser tab (test with a large fixture dataset).

## Security Requirements
- CSV export never includes data the current user isn't authorized to see (relies on the already-tenant-scoped API response — verify by test that export only ever reflects the authenticated org's data).

## Performance Requirements
- Chart re-renders are memoized (`useMemo`/`React.memo`) to avoid recomputation on unrelated state changes (e.g., sidebar toggle shouldn't re-render the trend chart).
- Date-range changes debounce API calls (avoid firing a new request per keystroke on manual date entry).

## Testing
- Component tests for each chart verifying: correct rendering with realistic fixture data (via MSW, per Phase 14 convention), correct empty-state rendering, correct single-data-point rendering.
- Unit tests for `buildCsv` covering column ordering, special-character escaping (commas/quotes in finding messages), and large-dataset correctness.

## Documentation
- `docs/frontend/analytics-charts.md`: chart inventory, data-source mapping (which API endpoint feeds which chart), and CSV export column reference.

## Definition of Done
- All charts render correctly against real seeded backend data end-to-end.
- Empty/single-point/large-dataset edge cases verified by tests.
- ESLint/Prettier/TypeScript checks pass.

## Git Commit
feat(analytics): implement trend, severity, and AI-agreement charts with CSV export

## Branch Name
feature/phase-15-charts-analytics

## PR Title
Phase 15: Charts & Analytics — Real-Data Visualizations and CSV Export

## PR Description
This PR implements the platform's analytics visualizations: trend, severity-breakdown, and AI-agreement charts consuming the real Phase 13 Dashboard API, a repository-health sparkline, and a tenant-safe CSV export utility. All charts explicitly handle empty and single-data-point states rather than rendering broken visuals. Reviewers should verify no client-side aggregation logic duplicates or diverges from the backend's computed values.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 16 — Background Jobs

## Act as
A Senior Backend Engineer specializing in distributed task queues and job orchestration (Celery/Redis).

## Objective
Wire the full asynchronous review-job pipeline using Celery: webhook-triggered and scheduled jobs flow through scanning (Phase 9) → static analysis (Phase 10) → AI review (Phase 11) → report generation (Phase 12) → GitHub comment posting (Phase 8), with correct state transitions, retries, and idempotency.

## Business Requirements
- Review jobs must execute asynchronously without blocking the API, must be resumable/retryable on transient failure, and must never leave a job stuck in an intermediate state indefinitely.

## Technical Requirements
- Implement `backend/src/app/infrastructure/workers/celery_app.py`: Celery application configured with Redis as broker+backend, task routing (separate queues: `scanning`, `analysis`, `ai_review`, `reporting`, `notifications` — enabling independent scaling per Phase 2 capacity plan).
- Implement the job orchestration as a Celery **chain/chord** (not one monolithic task): `run_scan_task` → `run_static_analysis_task` → `run_ai_review_task` → `generate_report_task` → `post_github_comment_task` / `send_notifications_task` (the last two potentially parallel via a `group`).
- Each task: loads its own DB session (per Phase 5 async engine, using a sync Celery-compatible session or `asgiref`/sync wrapper as appropriate — document the chosen approach explicitly), updates the `review_jobs.status` state machine (Phase 2) at start/success/failure, and calls the corresponding Phase 9–12 application service — tasks are thin orchestration wrappers, not reimplementations of business logic.
- Implement `backend/src/app/interface/workers/webhook_dispatcher.py`: consumes the Phase 8 webhook-derived domain event and kicks off the chain with the correct trigger context (PR vs. push vs. scheduled).
- Implement a Celery Beat schedule for full-repository scans (configurable cadence per repository, e.g., nightly) reading from a `repositories.scan_schedule` config (add via migration if not present).
- Implement automatic retry with exponential backoff for transient failures (network errors, rate limits) at the task level (`autoretry_for`, `retry_backoff`), with a max retry count after which the job is marked `failed` with a clear reason and the failure is surfaced (Phase 17 notification).

## Architecture Rules
- Celery tasks live only in `interface/workers/` (or a clearly-named `infrastructure/workers/tasks/` — pick one per Phase 3 conventions and apply consistently) and must call into `application/services/*` — no business logic written directly inside a `@celery_app.task` function body beyond orchestration/state-transition glue.
- Task idempotency: every task checks the current `review_jobs.status` before acting, so a duplicate/retried task invocation doesn't redo already-completed work or corrupt state (e.g., re-running `run_scan_task` on an already-scanned job is a safe no-op that returns the existing manifest).

## Coding Rules
- Full type hints on all task signatures; task payloads are typed (Pydantic models serialized to JSON for the Celery message body), not loosely-typed dicts.
- Every task has structured logging (Phase 5 structlog) bound with `job_id`/`organization_id`/`repository_id` context for full traceability across the pipeline.

## Folder Scope
- `backend/src/app/infrastructure/workers/celery_app.py`
- `backend/src/app/interface/workers/tasks/` (or agreed equivalent location)
- `backend/src/app/interface/workers/webhook_dispatcher.py`
- `backend/src/app/infrastructure/workers/beat_schedule.py`

## Files Allowed to Modify
- All files under folder scope, previously-stubbed Phase 8 webhook router (replace the "enqueue Celery task, stubbed" placeholder with the real `.delay()`/`.apply_async()` call), `.env.example`, `docker`/process-management docs (full Docker wiring is Phase 24, but document the `celery worker`/`celery beat` run commands here).

## Files Forbidden to Modify
- Phase 9/10/11/12 application-service internals (call them, don't rewrite their logic).

## Implementation Details
- Redis is used both as the Celery broker and (via a separate logical DB index or key prefix) the Phase 8 installation-token cache — document the shared-instance usage and namespace separation clearly to avoid key collisions.
- Job chain result propagation: each task returns a small, typed result object consumed by the next task in the chain (e.g., `run_scan_task` returns `scan_manifest_id`, consumed by `run_static_analysis_task`).
- Dead-letter handling: tasks that exhaust retries move the job to `failed` status with a persisted `failure_reason`, and a dedicated `failed_jobs` monitoring query is added to the dashboard repository (or referenced back to Phase 13 as a follow-up if out of this phase's direct scope — document the decision explicitly either way).

## Edge Cases
- Worker crash mid-task (process killed) — Celery's `acks_late`/`visibility_timeout` configured so the task is redelivered, and the idempotency checks above ensure safe reprocessing rather than duplicate side effects (e.g., must not post the same GitHub comment twice — dedupe via a `github_comment_posted_at` flag checked before `post_github_comment_task` acts).
- Two webhook events for the same commit arriving close together (e.g., `synchronize` fired twice) — job creation is idempotent per `(repository_id, commit_sha, trigger_type)` (unique constraint or existence-check before creating a new `review_jobs` row).
- Celery Beat scheduling a scan for a repository that was deleted since the schedule was set — task checks repository existence at execution time and no-ops cleanly if gone.

## Security Requirements
- Redis broker connection uses authentication/TLS as configured via `Settings` in non-local environments (documented, not hardcoded to an insecure default outside dev).
- Task payloads never carry raw secrets (tokens are re-fetched/re-derived within each task via the existing cached installation-token mechanism from Phase 8, not passed through the message queue).

## Performance Requirements
- Queue-per-stage routing allows independent worker-pool scaling (documented scaling knobs per queue, matching the Phase 2 capacity plan).
- Task time limits (`soft_time_limit`/`time_limit`) configured per task type to prevent a runaway task from occupying a worker slot indefinitely.

## Testing
- Unit tests for each task's idempotency check (calling the task twice on an already-completed stage is a safe no-op, verified against a fake/in-memory repository).
- Integration test running the full chain against a real (test) Redis + Postgres + Celery-eager-mode configuration, from webhook-dispatch through to report generation, using fixture repositories/mocked external calls (GitHub/Anthropic) from prior phases' test doubles.
- Test verifying retry/backoff triggers correctly on a simulated transient failure and that the job correctly transitions to `failed` after exhausting retries.
- Test verifying duplicate webhook-triggered job creation is prevented (unique constraint/existence-check).

## Documentation
- `docs/architecture/background-jobs.md`: full pipeline diagram (Mermaid), queue-per-stage table, retry/backoff policy per task, idempotency strategy, Celery Beat schedule configuration, and local run commands (`celery -A app.infrastructure.workers.celery_app worker`, `celery ... beat`).

## Definition of Done
- End-to-end pipeline (webhook → scan → static analysis → AI review → report → GitHub comment/notification) runs successfully in Celery eager-mode integration tests.
- Idempotency and retry behavior verified by dedicated tests.
- mypy/ruff clean.

## Git Commit
feat(workers): implement Celery-based review pipeline orchestration with idempotent, retryable tasks

## Branch Name
feature/phase-16-background-jobs

## PR Title
Phase 16: Background Jobs — Celery Pipeline Orchestration with Idempotency and Retries

## PR Description
This PR wires the full asynchronous review pipeline via Celery: queue-per-stage task routing, a chained scan→static-analysis→ai-review→report→notify workflow, Celery Beat scheduling for full repository scans, and idempotency/retry/dead-letter handling at every stage to guarantee jobs never get stuck or duplicate side effects (e.g., double-posted GitHub comments). Reviewers should verify the idempotency tests and the end-to-end eager-mode integration test covering the full pipeline.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 17 — Notifications

## Act as
A Senior Backend Engineer specializing in multi-channel notification systems.

## Objective
Implement the Notification Service: delivers real notifications (email, Slack, in-app) when review jobs complete, fail, or surface critical findings, using a pluggable provider architecture.

## Business Requirements
- Users/teams must be notified when a review job completes (especially with critical/high findings) or fails, via their configured channel(s), per Phase 1 FR.

## Technical Requirements
- Implement `backend/src/app/domain/ports/notification_provider.py`: `NotificationProviderPort` (`send(notification) -> DeliveryResult`).
- Implement adapters: `backend/src/app/infrastructure/external/notifications/email_provider.py` (real SMTP or a transactional email API such as SendGrid/SES — configurable via `Settings`), `slack_provider.py` (real Slack Incoming Webhook or Slack Web API integration).
- Implement `backend/src/app/application/services/notification_service.py`: `NotifyReviewJobCompleted`, `NotifyReviewJobFailed`, `NotifyCriticalFindings` use cases — reads the organization/user notification preferences (new `notification_preferences` table/migration: channel, event_type, enabled), renders a channel-appropriate message (reusing Phase 12's report summary data), and dispatches via the applicable provider(s).
- Add `backend/src/app/interface/api/routers/notification_preferences.py`: `GET`/`PUT /api/v1/users/{user_id}/notification-preferences` for users to configure their channels/thresholds (e.g., "only notify me for critical/high").
- Wire `NotifyReviewJobCompleted`/`Failed` as the final step(s) of the Phase 16 Celery chain (`send_notifications_task`).
- Persist every notification attempt (`notifications` table from Phase 6, extended if needed) with delivery status (`sent`/`failed`/`skipped_by_preference`) for auditability.

## Architecture Rules
- Each channel is an independent adapter implementing `NotificationProviderPort`; the service dispatches to all enabled-and-applicable providers for a given user/event without channel-specific branching logic outside the adapters themselves.
- Notification content rendering (subject/body per channel) uses templates (Jinja2 for email, Slack Block Kit JSON builder for Slack) — no ad-hoc string concatenation of dynamic content.

## Coding Rules
- Full type hints; provider failures are caught per-provider (one channel failing must not prevent delivery via other enabled channels) and logged/persisted individually.

## Folder Scope
- `backend/src/app/domain/ports/notification_provider.py`
- `backend/src/app/infrastructure/external/notifications/`
- `backend/src/app/application/services/notification_service.py`
- `backend/src/app/interface/api/routers/notification_preferences.py`
- New Alembic migration for `notification_preferences`.

## Files Allowed to Modify
- All files under folder scope, `.env.example`, `backend/pyproject.toml` (email/Slack SDK deps as needed), `backend/src/app/interface/workers/tasks/` (implement the real `send_notifications_task` body, replacing any earlier stub).

## Files Forbidden to Modify
- Phase 6/12/16 core files (consume, extend via migration, don't rewrite).

## Implementation Details
- Email provider uses a real SMTP/API integration with proper `From`/`Reply-To` configuration, HTML + plain-text multipart messages, and unsubscribe/preference-management link back to the frontend.
- Slack provider posts a formatted message (job status, severity summary, link to the report) using real Slack Block Kit JSON, with the webhook URL/Slack App credentials stored per-organization (new `organization_slack_integrations` table or reuse a generic `organization_integrations` table — decide and document).
- Notification preferences default sensibly (e.g., "notify on job completion with high/critical findings" enabled by default, full opt-out available) and are checked before any send is attempted (`skipped_by_preference` recorded, not silently dropped without trace).
- Retry policy for transient provider failures (SMTP timeout, Slack 5xx) with a small bounded retry count, distinct from and coordinated with the Phase 16 Celery task retry settings (avoid double-retrying at two layers uncoordinated).

## Edge Cases
- User has no notification channels configured — no notification attempted, logged as `skipped_by_preference`, not treated as an error.
- Slack webhook URL revoked/invalid — failure recorded per-notification, does not fail the overall job/task.
- Organization-wide "digest mode" (batch notifications rather than per-job) — explicitly documented as out-of-scope for v1 if not implemented, or implemented as a real preference option if in scope — decide explicitly and document, do not silently half-implement.

## Security Requirements
- Slack/email provider credentials (webhook URLs, SMTP/API keys) stored encrypted at rest and never logged.
- Notification content never includes secrets/tokens; only includes data the recipient is already authorized to view (report summary, links requiring auth to open).

## Performance Requirements
- Notification dispatch is fully asynchronous (Celery task), never blocking the main review pipeline's critical path beyond enqueueing.
- Bulk notification scenarios (organization with many watchers) are dispatched concurrently with a bounded concurrency limit, not sequentially one-by-one blocking.

## Testing
- Unit tests for `NotificationService` use cases using fake `NotificationProviderPort` implementations, verifying preference-based skip logic and per-channel independent failure handling.
- Integration tests for email/Slack adapters using mocked SMTP/HTTP transports (no real emails/Slack messages sent in tests).
- Test verifying a provider failure on one channel doesn't prevent delivery via another enabled channel for the same event.

## Documentation
- `docs/architecture/notifications.md`: supported channels, preference model, message templates per channel (with example renderings), retry policy.

## Definition of Done
- Notifications correctly dispatch per user preference to all enabled channels against fake/mocked provider transports in tests.
- Per-channel failure isolation verified by test.
- mypy/ruff clean.

## Git Commit
feat(notifications): implement pluggable email/Slack notification providers with per-user preferences

## Branch Name
feature/phase-17-notifications

## PR Title
Phase 17: Notifications — Multi-Channel, Preference-Driven Delivery

## PR Description
This PR implements the Notification Service: a `NotificationProviderPort`-based pluggable architecture with real email and Slack adapters, per-user/per-event notification preferences, template-driven channel-appropriate message rendering, and full delivery-attempt auditing. Notification dispatch is wired as the final async step of the Phase 16 pipeline. Reviewers should verify per-channel failure isolation and that preference-based skips are recorded, not silently dropped.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 18 — Logging

## Act as
A Senior Backend Engineer specializing in observability and structured logging for distributed systems.

## Objective
Elevate the baseline logging introduced in Phase 5 into a complete, consistent, production-grade structured logging strategy across the API, Celery workers, and frontend, with correlation IDs threaded end-to-end.

## Business Requirements
- Operators must be able to trace a single review job's entire lifecycle across API, webhook receipt, and every worker task via a single correlation ID, per Phase 1/2 NFRs.

## Technical Requirements
- Extend `backend/src/app/infrastructure/logging/logger.py`: finalize structlog processors (timestamp, log level, logger name, correlation ID, environment, secret redaction — extending Phase 5's redaction list to cover all secret field names introduced in Phases 7/8/11/17).
- Propagate a `correlation_id` (the `X-Request-ID` from Phase 5 for API-originated flows, or a generated `job_id`-derived ID for webhook/scheduled-originated flows) through the entire Celery chain (Phase 16) by binding it into each task's structlog context at task start, passed explicitly through task arguments/headers.
- Implement consistent log-level policy: `DEBUG` (verbose, dev-only, includes request/response bodies where not secret), `INFO` (key lifecycle events: job started/completed, notification sent), `WARNING` (recoverable issues: analyzer unavailable, notification skipped), `ERROR` (task/request failures with stack traces), documented explicitly per event type across all phases' code.
- Implement `backend/src/app/infrastructure/logging/audit_logger.py`: writes security/compliance-relevant events (login, role change, report download, org membership change) to the `audit_logs` table (Phase 6) as well as the structured log stream — distinct from general application logging.
- Implement frontend logging: a lightweight client-side error/event logger (`frontend/src/lib/logger.ts`) that captures unhandled errors and key user actions, sending them to a backend ingestion endpoint or a configured third-party sink (config-driven, no hardcoded vendor lock-in) — never logging PII beyond what's already visible to the authenticated user themselves.

## Architecture Rules
- All application code logs via the injected structlog logger obtained through a small `get_logger(__name__)` helper — never `print()`, never the stdlib `logging` module used directly and inconsistently alongside structlog.
- Audit logging is a distinct, mandatory call at defined security-relevant decision points (identified explicitly, not left to individual engineers' discretion) — implemented as a cross-cutting call from the relevant application services (auth, RBAC changes, report downloads).

## Coding Rules
- Full type hints on all logging helper functions; log calls always pass structured `key=value` context, never pre-formatted f-strings that bury structured data inside a single message string.

## Folder Scope
- `backend/src/app/infrastructure/logging/`
- Cross-cutting edits: bind correlation IDs at the entry points of every router and every Celery task across the codebase.
- `frontend/src/lib/logger.ts`

## Files Allowed to Modify
- All files under folder scope; targeted edits to existing routers/tasks from prior phases strictly to add/verify correlation-ID binding and log-level correctness (no unrelated logic changes).

## Files Forbidden to Modify
- Business logic behavior of any prior phase's use case (this phase only touches logging/observability plumbing).

## Implementation Details
- Correlation ID propagation: API middleware (Phase 5) generates/reads `X-Request-ID`; when a request enqueues a Celery task, the ID is passed as an explicit task kwarg/header and re-bound into structlog context at task start via a small `with_correlation_id()` context manager reused everywhere.
- Secret redaction processor uses an explicit denylist of field names (`api_key`, `token`, `password`, `secret`, `authorization`, `github_app_private_key`, etc.) plus a regex-based fallback for common token shapes (`ghp_`, `Bearer `) as defense-in-depth.
- Audit log events documented in a table: event type, actor, target, metadata captured, retention period.

## Edge Cases
- A Celery task retried after failure must retain (not regenerate) the original correlation ID so all attempts trace to the same job.
- Log volume from `DEBUG` level in production must be preventable via config (`LOG_LEVEL=INFO` in prod, enforced/documented default) to avoid cost/noise explosion.

## Security Requirements
- No secret ever appears in any log line, verified by an automated test asserting known secret patterns never appear in captured log output across a representative set of code paths.
- Audit logs are append-only from the application's perspective (no update/delete use case exposed for `audit_logs` rows).

## Performance Requirements
- Logging must not meaningfully add latency to the hot request path (structlog processors are lightweight; any I/O-bound sink, e.g., shipping to an external log service, is async/batched, not a synchronous blocking call per log line).

## Testing
- Unit tests for the secret-redaction processor (given known secret-shaped input, asserts redaction).
- Integration test verifying a correlation ID generated at the API layer is present in the logs emitted by every downstream Celery task in the chain for a given job (using a captured-log-output test harness).
- Unit tests for the audit logger writing expected rows for a login event and a role-change event.

## Documentation
- `docs/architecture/logging-and-observability.md`: log-level policy table, correlation-ID propagation diagram, audit-event catalogue, redaction denylist, frontend logging sink configuration.

## Definition of Done
- A single review job's full lifecycle can be filtered/traced by one correlation ID across API and all worker logs, verified by test.
- No secrets appear in logs, verified by test.
- mypy/ruff clean.

## Git Commit
feat(observability): implement end-to-end correlation-ID propagation, log-level policy, and audit logging

## Branch Name
feature/phase-18-logging

## PR Title
Phase 18: Logging — End-to-End Correlation IDs, Log Policy, and Audit Trail

## PR Description
This PR completes the platform's structured logging strategy: correlation IDs propagated from the originating API request or webhook through the entire Celery pipeline, a documented log-level policy applied consistently across all phases' code, a dedicated audit logger persisting security-relevant events, and frontend client-side error/event logging. Reviewers should verify the correlation-ID trace test and the secret-redaction test.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 19 — Error Handling

## Act as
A Senior Backend Engineer specializing in resilient API design and error-contract consistency.

## Objective
Implement a complete, consistent error-handling strategy across the API and background workers: a standardized error envelope, a full domain-exception hierarchy, and correct HTTP status-code mapping for every failure mode introduced in Phases 5–17.

## Business Requirements
- API consumers (frontend, external integrators) must receive consistent, actionable error responses for every failure scenario, never a raw stack trace or an ambiguous generic 500 where a more specific error is knowable.

## Technical Requirements
- Implement `backend/src/app/domain/exceptions.py`: a full exception hierarchy rooted at `AppError` (with `code`, `message`, `http_status_hint` fields) — subclasses for every domain error introduced across prior phases (`ConfigError` [Phase 5], `RateLimitedError`/`InstallationRevokedError` [Phase 8], `RepositoryTooLargeError`/`StaleReferenceError` [Phase 9], `AnalyzerUnavailableError` [Phase 10], `AiReviewUnavailableError`/`InvalidAiFindingError` [Phase 11], `ReportNotFoundError` [Phase 12], `CrossTenantAccessError` [Phase 13], etc.).
- Implement `backend/src/app/interface/api/error_handlers.py`: FastAPI exception handlers mapping each `AppError` subclass (and generic unhandled exceptions) to a standardized JSON error envelope: `{"error": {"code": str, "message": str, "correlation_id": str, "details": dict | None}}`, with correct HTTP status codes (400/401/403/404/409/422/429/500/503 as appropriate per error type).
- Audit every router from Phases 7–13 and ensure they raise the correct typed `AppError` subclass rather than generic `HTTPException` with ad-hoc strings, refactoring where inconsistent.
- Implement Celery-side error handling: tasks catch known `AppError` subclasses distinctly from unexpected exceptions, updating `review_jobs.status`/`failure_reason` with the structured error code+message (consumed by Phase 17 notifications and Phase 13 dashboard).
- Implement frontend error handling: the `api-client.ts` (Phase 14) parses the standardized error envelope and surfaces `error.message`/`error.code` consistently to UI error states, with a mapping table for user-friendly copy per known `code`.

## Architecture Rules
- Domain/application layers only ever raise `AppError` subclasses (or let truly unexpected exceptions propagate to be caught generically at the boundary) — no layer swallows an exception into a generic `Exception("something went wrong")` losing the original type/context.
- HTTP status mapping lives only in `interface/api/error_handlers.py` (a single source of truth) — no router hardcodes a status code inconsistent with this mapping.

## Coding Rules
- Full type hints; every custom exception has a docstring explaining when it's raised and what the caller should do.
- Error codes are a stable, documented, versioned string enum (e.g., `REPOSITORY_TOO_LARGE`, `CROSS_TENANT_ACCESS`) — never a raw class name or a message string used as a de facto code.

## Folder Scope
- `backend/src/app/domain/exceptions.py`
- `backend/src/app/interface/api/error_handlers.py`
- Targeted refactors across `backend/src/app/interface/api/routers/*` and `backend/src/app/interface/workers/tasks/*` to use the new hierarchy consistently.
- `frontend/src/services/api-client.ts` (error parsing), `frontend/src/lib/error-messages.ts` (code→friendly-message map).

## Files Allowed to Modify
- All files under folder scope, with router/task edits limited strictly to exception raising/handling (no behavior changes to business logic).

## Files Forbidden to Modify
- Domain business logic beyond exception typing; database schema (no migration expected in this phase unless a genuinely new `failure_reason` column is needed, in which case add and document it explicitly).

## Implementation Details
- Error envelope always includes `correlation_id` (Phase 18) so a user-reported error can be traced directly to backend logs.
- 429 responses (rate-limited scenarios, e.g., Phase 8 GitHub rate limits surfacing to a manual "trigger scan now" API call) include a `Retry-After` header populated from the underlying error's known reset time where available.
- Validation errors (Pydantic 422s) are passed through FastAPI's default mechanism but reshaped into the same standardized envelope for consistency (`code: "VALIDATION_ERROR"`, `details` containing field-level errors).

## Edge Cases
- An entirely unexpected/unmapped exception (a genuine bug) still returns a safe, generic 500 envelope (`code: "INTERNAL_ERROR"`) without leaking a stack trace to the client, while the full stack trace is still logged server-side (Phase 18) with the correlation ID for debugging.
- Nested errors (an `AiReviewUnavailableError` occurring inside a task that's part of a larger chain) must not crash the entire chain uninformatively — the chain's overall job status reflects the specific originating error.

## Security Requirements
- Error messages returned to clients never leak internal implementation details (file paths, SQL fragments, stack traces) — verified by a test scanning error responses for common leakage patterns.
- `CrossTenantAccessError` responses are intentionally generic (403 "not found or access denied") to avoid confirming the existence of resources in other tenants (avoid tenant-enumeration via error-message differences).

## Performance Requirements
- Exception handling adds negligible overhead (no expensive operations, e.g., no synchronous external calls, inside exception handlers).

## Testing
- Unit tests asserting every custom `AppError` subclass maps to its documented HTTP status via the error handler.
- Integration tests hitting each router's known failure paths (from Phases 7–13) and asserting the standardized envelope shape and correct status code.
- A leakage test asserting no response body across a broad sample of endpoints contains a stack trace, file path, or SQL fragment.
- Frontend tests verifying `api-client.ts` correctly surfaces `error.code`/`error.message` into the UI error state.

## Documentation
- `docs/api/error-handling.md`: full error-code catalogue (code, HTTP status, meaning, typical cause, suggested client action), the standardized envelope schema, and the leakage-prevention policy.

## Definition of Done
- Every known failure mode from Phases 5–17 returns the standardized, correctly-status-coded error envelope, verified by tests.
- No response leaks internal details, verified by a leakage test.
- mypy/ruff clean.

## Git Commit
feat(error-handling): implement standardized exception hierarchy, error envelope, and status-code mapping across API and workers

## Branch Name
feature/phase-19-error-handling

## PR Title
Phase 19: Error Handling — Standardized Exception Hierarchy and Response Contract

## PR Description
This PR establishes a complete, consistent error-handling contract: a domain exception hierarchy covering every failure mode introduced since Phase 5, a single-source-of-truth HTTP status mapping, a standardized JSON error envelope including correlation IDs, and matching frontend error-surfacing logic. Prior routers/tasks are refactored to use typed exceptions instead of ad-hoc error handling. Reviewers should verify the leakage-prevention test and confirm every endpoint's known failure paths now return the standardized envelope.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 20 — Configuration Management

## Act as
A Senior DevOps/Backend Engineer specializing in twelve-factor configuration and multi-environment deployment.

## Objective
Consolidate and harden configuration management across backend, workers, and frontend into a single, validated, environment-aware system supporting local, staging, and production, with no configuration drift or hardcoded values remaining anywhere in the codebase.

## Business Requirements
- The same codebase must deploy correctly to local, staging, and production purely via environment/config changes, with zero code changes, per twelve-factor principles.

## Technical Requirements
- Audit and consolidate all `Settings` usage (Phase 5) into a single well-organized `backend/src/app/infrastructure/config/settings.py` with nested config groups (`DatabaseSettings`, `RedisSettings`, `GithubSettings`, `AnthropicSettings`, `AuthSettings`, `NotificationSettings`, `LoggingSettings`) using `pydantic-settings` `BaseSettings` with `env_nested_delimiter`.
- Implement environment-specific validation: production `Settings` construction fails fast if any required secret is missing or if insecure defaults (e.g., CORS wildcard, debug mode) are detected — an explicit `Settings.validate_for_environment()` check run at startup.
- Implement `backend/src/app/infrastructure/config/feature_flags.py`: a small, explicit feature-flag mechanism (env-driven initially, with a documented upgrade path to a dynamic flag service later — YAGNI, don't over-build now) for toggling e.g. new analyzer adapters or AI providers per environment.
- Consolidate frontend config into `frontend/src/config/env.ts` reading only `VITE_`-prefixed variables, with a runtime validation check (fails loudly in dev if a required variable is missing, rather than silently using `undefined`).
- Audit the entire codebase (all phases so far) for any remaining hardcoded value that should be configurable (URLs, timeouts, limits, thresholds) and migrate each to the appropriate `Settings` group, documenting every migrated value.
- Produce environment-specific example files: `.env.example` (local), `.env.staging.example`, `.env.production.example` (documented, no real secrets).

## Architecture Rules
- `Settings` is constructed exactly once at application/worker startup (composition root) and injected everywhere via dependency injection — no module reaches for a fresh `Settings()` instance ad hoc elsewhere in the codebase (refactor any violations found during the audit).

## Coding Rules
- Full type hints on every settings field, with sensible types (not everything as `str` — use `int`, `bool`, `HttpUrl`, `SecretStr` for secrets specifically, so secrets are never accidentally printed via `repr()`/logging).

## Folder Scope
- `backend/src/app/infrastructure/config/`
- `frontend/src/config/env.ts`
- Targeted edits anywhere a hardcoded value is found during the audit (documented in the PR description with a full list).

## Files Allowed to Modify
- All files under folder scope; any file touched purely to replace a hardcoded value with a `Settings` reference.

## Files Forbidden to Modify
- Business logic behavior (this phase only changes the *source* of configuration values, not what they control).

## Implementation Details
- `SecretStr` used for all credential fields (`ANTHROPIC_API_KEY`, `JWT_PRIVATE_KEY`, `GITHUB_APP_PRIVATE_KEY`, SMTP/Slack credentials) so accidental logging renders as `**********`.
- `validate_for_environment()` checks: `ENVIRONMENT=production` implies `DEBUG=false`, CORS origins is a non-empty explicit list, `LOG_LEVEL` is not `DEBUG`, all required secrets are non-empty.
- Feature flags documented in a table: flag name, default per environment, purpose, owner phase.

## Edge Cases
- A required production secret present but empty-string (not `None`) — validation must catch this too (`SecretStr` empty check), not just presence.
- Local dev `.env` accidentally committed — verified by a pre-commit hook (extend Phase 4's `.gitignore`/pre-commit config) that blocks committing files matching `.env` (excluding `.env.example`).

## Security Requirements
- No secret value ever appears in `repr()`/`str()` output of any `Settings` object (verified by test) thanks to `SecretStr`.
- Production `Settings` validation is enforced at startup, not optional/skippable (the app refuses to boot in production with an invalid config, failing loudly rather than degrading silently).

## Performance Requirements
- Settings are loaded/validated once at startup; no per-request environment-variable lookups anywhere (audit confirms this).

## Testing
- Unit tests for `Settings.validate_for_environment()` covering: valid production config passes, missing secret fails, insecure CORS/log-level in production fails.
- Test asserting `str(settings)`/`repr(settings)` never exposes a real secret value.
- A codebase-audit test (e.g., a simple grep-based test or `ast`-based static check) asserting no remaining `os.environ` direct access exists outside the `infrastructure/config/` module.

## Documentation
- `docs/architecture/configuration-management.md`: full settings reference table (name, group, type, required, default, description, which phase introduced it), feature-flag catalogue, environment-promotion process (local → staging → production).

## Definition of Done
- All configuration is centralized, typed, and validated per environment.
- No hardcoded configurable values remain in the codebase, verified by the audit list in the PR description.
- No secret is ever exposed via logging/`repr`, verified by test.

## Git Commit
refactor(config): consolidate and harden environment-aware configuration with fail-fast production validation

## Branch Name
refactor/phase-20-configuration-management

## PR Title
Phase 20: Configuration Management — Centralized, Validated, Environment-Aware Settings

## PR Description
This PR consolidates all backend and frontend configuration into a single, typed, environment-aware `Settings` system with `SecretStr`-protected credentials, fail-fast production validation, a lightweight feature-flag mechanism, and a full audit removing every remaining hardcoded configurable value found in the codebase (enumerated in this description). Reviewers should confirm the audit list is complete and that the production-validation and secret-non-leakage tests pass.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 21 — Unit Tests

## Act as
A Senior QA Engineer and Backend/Frontend Engineer specializing in test strategy and coverage for enterprise systems.

## Objective
Audit and complete unit-test coverage across every domain/application-layer module introduced in Phases 5–20, closing gaps left by individual phases and establishing an enforced minimum coverage threshold.

## Business Requirements
- Business-critical logic (auth, RBAC, scan guardrails, static-analysis normalization, AI-finding validation, report aggregation, notification preferences, error mapping) must be fully unit-tested in isolation, independent of any real external system.

## Technical Requirements
- Run a full coverage report (`pytest --cov=app --cov-report=term-missing`) against the current codebase and produce `docs/testing/coverage-baseline.md` documenting the starting coverage per module.
- Write/complete unit tests for every `domain/` and `application/` module lacking adequate coverage, using fakes/stubs for all `Port` interfaces (never a real DB/HTTP call in a unit test) — specifically close gaps in: `auth_service`, `github_installation_service`, `scan_service`, `static_analysis_service` (severity mapping edge cases), `ai_review_service` (validation/dedup edge cases), `report_service` (statistics edge cases), `dashboard_service`, `notification_service`, `exceptions`/error mapping (Phase 19), `Settings` validation (Phase 20).
- Configure `pytest.ini`/`pyproject.toml` `[tool.pytest.ini_options]` and `[tool.coverage]` to enforce a minimum coverage threshold (e.g., 90% for `domain`/`application`, 80% overall) with `--cov-fail-under` wired for local and later CI use (Phase 26).
- Implement/complete frontend unit tests (Vitest) for all pure utility functions and hooks introduced across Phases 14/15 (`buildCsv`, severity-color mapping, auth-token refresh logic, error-message mapping) achieving equivalent coverage rigor.
- Establish shared test fixtures/factories (`backend/tests/factories.py` using `factory_boy` or hand-written typed builder functions) to reduce duplication and keep test data realistic and consistent across test files — not copy-pasted ad hoc objects per test.

## Architecture Rules
- Unit tests never touch a real database, real filesystem, or real network — any test requiring those belongs in `tests/integration/` (Phase 22), not here. Tests violating this are relocated/rewritten as part of this phase's audit.
- Test doubles for `Port` interfaces (`repository_fetcher`, `static_analyzer`, `ai_review_provider`, `notification_provider`, `scm_provider`, `oauth_provider`) are centralized as reusable fakes under `backend/tests/fakes/`, not redefined inline per test file.

## Coding Rules
- Full type hints in test code too; test function names describe the scenario and expectation clearly (`test_refresh_token_reuse_revokes_token_family`), not `test_1`/`test_case_a`.
- Arrange-Act-Assert structure consistently applied; no test asserts on incidental/unrelated side effects.

## Folder Scope
- `backend/tests/unit/`
- `backend/tests/fakes/`
- `backend/tests/factories.py`
- `frontend/src/**/*.test.ts(x)` (pure logic/hooks only)

## Files Allowed to Modify
- All files under folder scope; no production code changes except where a bug is discovered during test-writing (documented explicitly and fixed with a corresponding regression test).

## Files Forbidden to Modify
- Production business logic beyond genuine bug fixes discovered and clearly called out.

## Implementation Details
- `backend/tests/fakes/fake_scm_provider.py`, `fake_ai_review_provider.py`, `fake_repository_fetcher.py`, `fake_notification_provider.py`, `fake_oauth_provider.py`, `fake_static_analyzer.py` — each a minimal, realistic in-memory implementation of the corresponding `Port`, configurable per test (e.g., "return these findings", "raise this error").
- `backend/tests/factories.py`: `make_organization()`, `make_user()`, `make_repository()`, `make_review_job()`, `make_finding()` — typed builder functions with sensible defaults and override kwargs.
- Coverage report committed as a baseline artifact reference in docs (not the raw HTML report itself, just the summary numbers and gap analysis).

## Edge Cases
- Explicitly test previously-implicit edge cases across phases: token-family revocation reuse (Phase 7), oversized-repo rejection (Phase 9), analyzer-unavailable partial failure (Phase 10), AI hallucination rejection (Phase 11), zero-finding report rendering (Phase 12), cross-tenant denial (Phase 13), notification preference skip (Phase 17), every custom exception's status mapping (Phase 19).

## Security Requirements
- Tests must not use real secrets/credentials anywhere, even fake-looking ones resembling real formats in a way that could be mistaken for leaked real credentials — use clearly fake placeholder values (e.g., `fake-test-token-not-real`).

## Performance Requirements
- Full unit-test suite (excluding integration/E2E) must run in under a documented target time (e.g., under 60 seconds) to keep the inner dev loop fast — flag and fix any accidentally-slow "unit" test found to be doing real I/O.

## Testing
- (This entire phase is testing.) Deliverable: coverage report showing ≥90% domain/application coverage and ≥80% overall backend coverage; equivalent frontend coverage report for utilities/hooks.

## Documentation
- `docs/testing/unit-testing-strategy.md`: fakes/factories catalogue, coverage thresholds and rationale, how to add a new fake for a new `Port`, before/after coverage numbers.
- `docs/testing/coverage-baseline.md` (the audit snapshot referenced above).

## Definition of Done
- Coverage thresholds met and enforced via `--cov-fail-under` locally.
- Every listed critical-path edge case has an explicit passing test.
- Any bugs found during this phase are fixed and separately called out with their own regression test.

## Git Commit
test(unit): close coverage gaps across domain/application layers, add shared fakes/factories, enforce coverage threshold

## Branch Name
test/phase-21-unit-tests

## PR Title
Phase 21: Unit Tests — Full Domain/Application Coverage with Enforced Threshold

## PR Description
This PR audits and completes unit-test coverage across every domain and application module introduced since Phase 5, introduces centralized, reusable fakes for every port interface and typed test-data factories, and enforces a minimum coverage threshold (90% domain/application, 80% overall) for both backend and frontend. Any bugs discovered while writing tests are fixed and called out explicitly with their own regression test. Reviewers should check the before/after coverage numbers in `docs/testing/coverage-baseline.md`.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 22 — Integration Tests

## Act as
A Senior QA Engineer specializing in integration testing for multi-service backend systems.

## Objective
Implement a comprehensive integration-test suite exercising real database, real Redis, real Celery (eager or dedicated test broker), and mocked-at-the-HTTP-boundary external services (GitHub, Anthropic, email/Slack), verifying that components genuinely wired together behave correctly end-to-end within the backend.

## Business Requirements
- Confidence that the full backend stack (API + DB + queue + workers) functions correctly together, not just each unit in isolation, before any deployment.

## Technical Requirements
- Set up `backend/tests/integration/conftest.py`: real Postgres and Redis test instances via `testcontainers` (or docker-compose test services — pick one and document why), with per-test transactional rollback or full schema reset between tests for isolation.
- Implement integration tests per major flow, each exercising real DB/repository-layer code (not fakes) with HTTP-boundary mocking only for genuinely external third parties (`respx` for GitHub/Anthropic HTTP calls, mocked SMTP/Slack transport):
  - Full auth flow: OAuth callback → JWT issuance → protected-route access → refresh rotation → reuse-detection.
  - GitHub webhook flow: signature verification → idempotent job creation → duplicate-delivery handling.
  - Full review pipeline: scan → static analysis (real tool subprocess execution against fixture repos) → AI review (mocked Anthropic HTTP responses) → report generation → GitHub comment posting (mocked) → notification dispatch (mocked) — run via Celery eager mode.
  - Dashboard API: seeded multi-week dataset → trend/summary endpoint correctness, including cross-tenant denial.
  - Report retrieval: access-controlled download, PDF/HTML rendering correctness against realistic data volumes.
- Implement a `backend/tests/integration/README.md` explaining how to run this suite locally (`docker compose -f docker-compose.test.yml up -d && pytest tests/integration`).
- Wire coverage collection for this suite separately (`--cov` scoped to `infrastructure/persistence` and cross-module interaction paths that unit tests intentionally don't cover).

## Architecture Rules
- Integration tests must exercise real repository implementations against a real database — the entire point of this phase is to catch issues unit tests (with fakes) cannot, such as incorrect SQL, migration/model mismatches, or real serialization issues.
- External third-party HTTP calls (GitHub, Anthropic, SMTP, Slack) are mocked strictly at the transport boundary (`respx`/`httpx` mock transport, `aiosmtpd`-based test SMTP server or mock) — never by swapping in the unit-test fakes from Phase 21 (that would defeat the purpose of testing the real adapter code).

## Coding Rules
- Full type hints; test database state is created via the Phase 21 factories where they produce ORM-compatible objects, or dedicated integration-test seed helpers if factories are pure-domain-object-only (bridge cleanly, document the choice).

## Folder Scope
- `backend/tests/integration/`
- `docker-compose.test.yml` (test-only service definitions for Postgres/Redis, isolated from dev/prod compose files which are Phase 25's concern — a minimal test-scoped file is appropriate here).

## Files Allowed to Modify
- All files under folder scope; no production code changes except genuine bugs found (documented, with regression coverage).

## Files Forbidden to Modify
- Production business logic beyond genuine bug fixes, explicitly called out.

## Implementation Details
- Each integration test class targets one bounded flow, uses `pytest.mark.integration` for selective running (`pytest -m integration`), and resets/migrates the test database (`alembic upgrade head` against the test DB, once per session, with per-test cleanup via transactions or truncation).
- Fixture repositories for static-analysis integration tests reused/extended from Phase 10's fixture repos (small repos with known, intentionally-introduced issues per language).
- `respx` mock routes configured to return realistic response payloads matching GitHub's/Anthropic's actual documented schemas (cross-checked against the typed Pydantic models from Phases 8/11, not hand-waved shapes).

## Edge Cases
- Full pipeline test explicitly covering a partial-failure scenario (static analysis succeeds, AI review's mocked Anthropic call returns a 500) verifying the job still completes with partial results and a `failure_reason` recorded, per Phase 11/16/19 behavior.
- Webhook idempotency integration test sending the identical payload twice with the same `X-GitHub-Delivery` header and asserting exactly one `review_jobs` row is created.
- Concurrent job creation race (two near-simultaneous webhook deliveries for the same commit) — verified against the real DB unique constraint from Phase 16, not just unit-level logic.

## Security Requirements
- No integration test uses real third-party credentials; `respx`/mock transports fully intercept all outbound HTTP in this suite (verified by network-egress assertion/test-environment lockdown so a misconfigured test can't accidentally hit a real external API).

## Performance Requirements
- Integration suite documented target runtime (e.g., under 5 minutes) to remain practical for pre-merge CI (Phase 26); parallelizable test classes where DB isolation allows (`pytest-xdist` with per-worker schema/database, if adopted — document the approach).

## Testing
- (This entire phase is testing.) Deliverable: a green, real-DB-backed integration suite covering every major cross-component flow listed above, including the specific edge cases.

## Documentation
- `docs/testing/integration-testing-strategy.md`: what this suite covers vs. unit tests vs. E2E (Phase 23), how test isolation works, how to run locally, `docker-compose.test.yml` reference.

## Definition of Done
- All listed flows pass against real Postgres/Redis/Celery-eager-mode with correctly mocked third-party HTTP boundaries.
- Concurrency/idempotency edge cases pass against real DB constraints, not just in-memory logic.
- Suite runtime meets the documented target.

## Git Commit
test(integration): implement real-DB/queue integration suite covering auth, webhooks, full review pipeline, and dashboard

## Branch Name
test/phase-22-integration-tests

## PR Title
Phase 22: Integration Tests — Real Database, Queue, and Mocked-Boundary Service Verification

## PR Description
This PR implements the integration-test suite: real Postgres/Redis-backed tests (via testcontainers) covering the full auth flow, GitHub webhook idempotency, the complete review pipeline in Celery eager mode (with `respx`-mocked GitHub/Anthropic HTTP boundaries), and dashboard/report endpoints against seeded realistic datasets. Concurrency and partial-failure edge cases are explicitly verified against real database constraints. Reviewers should confirm no test reaches a real external service and that suite runtime meets the documented target.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 23 — End-to-End Tests

## Act as
A Senior QA Engineer specializing in end-to-end browser automation for full-stack SaaS applications.

## Objective
Implement a full end-to-end (E2E) test suite using Playwright, exercising the real frontend against a real running backend (containerized or locally orchestrated) through complete user journeys, from login through reviewing findings.

## Business Requirements
- Confidence that the entire system — frontend, backend, database, and (mocked-at-the-boundary) third parties — works correctly from a real user's perspective before release.

## Technical Requirements
- Set up `e2e/` (or `frontend/e2e/`) Playwright project: config for running against a locally-orchestrated stack (backend + Postgres + Redis + Celery worker + frontend dev/preview server), with a documented one-command bootstrap (`docker compose -f docker-compose.e2e.yml up -d && npm run e2e`).
- Implement E2E test journeys:
  - Login journey: "Sign in with GitHub" → OAuth callback (using a test double GitHub OAuth server or a pre-seeded test user/session bypass documented explicitly for E2E-only use, never enabled in production) → lands on dashboard.
  - Repository/job journey: navigate from dashboard → repository list → repository detail → review job detail → findings table, verifying real data seeded via a backend test-seed script is displayed correctly, including filters/pagination interaction.
  - Notification-preferences journey: user updates their notification preferences via the UI and the change persists (verified by reloading and re-reading the real backend state).
  - Report download journey: user downloads a PDF/HTML report and the file is verified to be non-empty and correctly named.
  - Access-control journey: a user without sufficient role is denied access to an admin-only view/action in the UI (button hidden/disabled and/or backend call rejected, both verified).
- Implement `e2e/fixtures/seed.ts` (or a backend-side seed script invoked via a test-only API/CLI) to deterministically seed known data before each journey, and tear it down after.

## Architecture Rules
- E2E tests interact with the application exclusively through the UI (clicks, form fills, navigation) as a real user would — they do not call internal APIs directly except for setup/teardown seeding via an explicitly test-only mechanism, clearly isolated from production code paths (e.g., a seed script/CLI command, not a hidden backdoor endpoint exposed in production).
- Any test-only bypass (e.g., simulated OAuth) is implemented behind an environment flag that is provably disabled/absent in staging and production configurations (cross-reference Phase 20's `validate_for_environment`).

## Coding Rules
- Full TypeScript typing in Playwright test/page-object code; use the Page Object Model pattern (`e2e/pages/DashboardPage.ts`, `LoginPage.ts`, etc.) rather than inline selectors scattered across test files.

## Folder Scope
- `e2e/` (or `frontend/e2e/`)
- `backend/scripts/seed_e2e_data.py` (test-only seed/teardown script, clearly named and documented as non-production).

## Files Allowed to Modify
- All files under folder scope; `docker-compose.e2e.yml` (new, test-only orchestration file); minimal, clearly-flagged backend additions strictly for enabling a safe E2E test-auth bypass (documented and gated per the Architecture Rules above).

## Files Forbidden to Modify
- Production business logic beyond the explicitly-gated, environment-flagged E2E test-auth mechanism described above.

## Implementation Details
- Page Object Model classes encapsulate selectors and interactions per page (`LoginPage`, `DashboardPage`, `RepositoryDetailPage`, `JobDetailPage`, `FindingsTablePage`, `NotificationPreferencesPage`), reused across multiple test files.
- Seed script creates a deterministic organization/user/repository/review-job/findings dataset with known values asserted against in the tests (exact counts, exact severities) — not "some data exists" vague assertions.
- Visual/network flakiness mitigated via Playwright's built-in auto-waiting and explicit `expect(...).toBeVisible()`/`toHaveText()` assertions rather than arbitrary `sleep`/timeouts.

## Edge Cases
- Slow-loading dashboard (simulate via network throttling in a dedicated test) still resolves to the correct final state without a false failure, verified via proper Playwright waiting rather than fixed timeouts.
- Session expiry mid-journey (short-lived test JWT) triggers the expected re-login flow in the UI, verified end-to-end.

## Security Requirements
- The E2E test-auth bypass mechanism is provably inert outside the `e2e`/local-test environment flag (a dedicated Phase-20-style config test asserts `validate_for_environment()` rejects a production config with the bypass flag enabled).

## Performance Requirements
- Full E2E suite documented target runtime (e.g., under 10 minutes) suitable for pre-release CI (Phase 26); tests parallelized across Playwright workers where seed-data isolation allows (distinct seeded organizations per parallel worker).

## Testing
- (This entire phase is testing.) Deliverable: a green E2E suite covering all listed journeys against a fully-orchestrated real stack.

## Documentation
- `docs/testing/e2e-testing-strategy.md`: journey inventory, Page Object Model conventions, seed/teardown data contract, how the test-auth bypass is gated and verified inert in production, local run instructions.

## Definition of Done
- All listed user journeys pass against a real, fully-orchestrated stack.
- The test-auth bypass is verified inert in production-configured settings by a dedicated test.
- Suite runtime meets the documented target.

## Git Commit
test(e2e): implement Playwright end-to-end suite covering login, review, findings, notifications, and access-control journeys

## Branch Name
test/phase-23-end-to-end-tests

## PR Title
Phase 23: End-to-End Tests — Full User Journey Verification with Playwright

## PR Description
This PR implements the full end-to-end test suite using Playwright and the Page Object Model pattern, covering login, repository/job/findings navigation, notification-preference persistence, report download, and role-based access-control journeys against a fully-orchestrated real stack (frontend, backend, database, queue, worker). A gated, environment-flagged test-auth bypass enables deterministic login testing and is verified inert outside local/E2E environments via a dedicated configuration test. Reviewers should confirm this inertness test and the deterministic seed/teardown data contract.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 24 — Docker

## Act as
A Senior DevOps Engineer specializing in container image design for Python/Node.js production services.

## Objective
Implement production-grade, minimal, secure Dockerfiles for the backend API, Celery worker/beat, and frontend, using multi-stage builds — no development-only shortcuts baked into production images.

## Business Requirements
- Every service must be deployable as a container with a small, secure, reproducible image built from this project's real source (no unrelated placeholder images).

## Technical Requirements
- Implement `backend/Dockerfile`: multi-stage build — a `builder` stage installing Poetry dependencies into a virtualenv/wheel cache, and a slim `runtime` stage (e.g., `python:3.12-slim`) copying only the built virtualenv + application source, running as a non-root user, with `HEALTHCHECK` calling the real Phase 5 `/health` endpoint.
- Implement `backend/Dockerfile.worker` (or a shared base image with a different `CMD`/entrypoint) for the Celery worker/beat processes, including any system dependencies required by Phase 10's static-analysis tools (Node.js for ESLint, Semgrep's runtime requirements) installed in the runtime stage deliberately and documented (not accidentally bloating the API image with tools it doesn't need — separate images/stages for API vs. worker where dependency sets diverge).
- Implement `frontend/Dockerfile`: multi-stage build — a `builder` stage running `npm ci && npm run build`, and a minimal static-serving `runtime` stage (e.g., `nginx:alpine` or a small Node static server) serving the built assets, with a real `nginx.conf` (or equivalent) configuring correct caching headers, gzip/brotli compression, and an SPA fallback route.
- Add `.dockerignore` files (backend and frontend) excluding `node_modules`, `.venv`, test artifacts, `.git`, `docs/`, and other non-runtime content to keep build context minimal and images clean.
- Pin exact base image versions (digest or explicit tag, not `latest`) for reproducibility.

## Architecture Rules
- Images are built strictly from this repository's real source and dependency manifests (`pyproject.toml`/`poetry.lock`, `package.json`/`package-lock.json`) — no vendored/copied third-party image content beyond official public base images.
- API and worker images share a common `builder` stage (via Docker multi-stage `FROM builder AS ...` reuse or a shared base image) to avoid duplicated build logic while allowing divergent runtime dependencies.

## Coding Rules
- Dockerfiles follow best practices: layer ordering for cache efficiency (dependency install before source copy), explicit `WORKDIR`, non-root `USER`, no secrets baked into image layers (verified — no `ARG`/`ENV` carrying real secret values; secrets are injected at runtime only, per Phase 20).

## Folder Scope
- `backend/Dockerfile`
- `backend/Dockerfile.worker` (or documented shared-base equivalent)
- `frontend/Dockerfile`
- `.dockerignore` (backend and frontend)
- `frontend/nginx.conf` (or equivalent static-serving config)

## Files Allowed to Modify
- All files under folder scope.

## Files Forbidden to Modify
- Application source code (this phase packages existing code, it does not change behavior).

## Implementation Details
- Backend runtime stage: `COPY --from=builder /app/.venv /app/.venv`, `ENV PATH="/app/.venv/bin:$PATH"`, `COPY ./src ./src`, `USER appuser`, `HEALTHCHECK CMD curl -f http://localhost:8000/api/v1/health || exit 1`.
- Worker image additionally installs Node.js (for ESLint, Phase 10) and confirms `semgrep`/`ruff`/`bandit` binaries are present and callable (a build-time smoke check running `semgrep --version` etc. as part of the Docker build, failing the build if a required tool is missing rather than discovering it at runtime).
- Frontend `nginx.conf`: serves `index.html` for all non-file routes (SPA fallback), sets long cache `Cache-Control` headers on hashed static assets, gzip enabled for text-based assets.

## Edge Cases
- Build must succeed reproducibly from a clean checkout with no reliance on the host machine's local state (verified by building in a clean CI-like environment, e.g., `docker build --no-cache`).
- Worker image's static-analysis tool versions must be pinned (exact versions in `pyproject.toml`/an explicit Node package for ESLint/Semgrep) so image rebuilds don't silently drift tool behavior/output.

## Security Requirements
- Containers run as non-root users.
- No secrets present in any image layer (verified via `docker history`/a layer-inspection check as part of this phase's validation).
- Base images pinned to specific versions/digests to avoid unexpected upstream changes; a documented process for periodic base-image updates (feeds into Phase 29 security audit).

## Performance Requirements
- Final image sizes documented (target: backend API image reasonably slim by excluding worker-only tool dependencies; worker image larger but justified) with a before/after size comparison in the PR description.
- Multi-stage build cache layering verified to make incremental rebuilds fast (dependency layer only rebuilds when lockfiles change).

## Testing
- Build all three images locally (`docker build`) and verify: backend API image boots and its `/health` check passes against a linked test Postgres/Redis; worker image can execute a real static-analysis tool invocation (`semgrep --version` succeeds inside the container); frontend image serves the built app and returns the SPA fallback correctly for a client-side route.
- A smoke-test script (`scripts/smoke-test-images.sh`) automating the above checks, runnable in CI (Phase 26).

## Documentation
- `docs/deployment/docker-images.md`: image inventory (name, purpose, base image, key dependencies), build instructions, image-size table, non-root/security notes, tool-version pinning policy.

## Definition of Done
- All three images build successfully from a clean checkout and pass their respective smoke tests.
- No secrets present in any image layer, verified by inspection.
- Documentation matches the actual final Dockerfiles exactly.

## Git Commit
feat(docker): implement multi-stage, non-root, security-hardened Dockerfiles for API, worker, and frontend

## Branch Name
feature/phase-24-docker

## PR Title
Phase 24: Docker — Production-Grade Multi-Stage Images for API, Worker, and Frontend

## PR Description
This PR implements minimal, security-hardened, multi-stage Dockerfiles for the backend API, Celery worker (including its static-analysis tool dependencies), and the frontend (served via Nginx with correct SPA/caching configuration), plus a smoke-test script verifying each image boots and functions correctly. All images run as non-root, pin base-image versions, and contain no baked-in secrets. Reviewers should check the image-size comparison table and confirm the smoke tests pass on a clean build.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 25 — Docker Compose

## Act as
A Senior DevOps Engineer specializing in local development and staging orchestration with Docker Compose.

## Objective
Implement a complete local-development Docker Compose stack wiring together all Phase 24 images plus Postgres, Redis, and any supporting services (mailhog for local email testing), enabling a genuine one-command full-stack local environment.

## Business Requirements
- A new engineer must be able to run one command and have the entire platform (API, worker, beat, frontend, DB, queue) running locally against real (not mocked) inter-service networking.

## Technical Requirements
- Implement `docker-compose.yml` (development): services for `api` (Phase 24 backend image, built from local Dockerfile with a bind-mount for live-reload in dev), `worker`, `beat`, `frontend` (dev-mode Vite server or the built Nginx image — document the chosen dev-experience trade-off), `postgres` (with a named volume for persistence and a real init/health check), `redis` (with health check), `mailhog` (local SMTP capture for verifying Phase 17 email notifications without sending real emails).
- Configure explicit service dependencies (`depends_on` with `condition: service_healthy`) so `api`/`worker` wait for `postgres`/`redis` to be genuinely ready, not just "container started".
- Wire environment variables via a single `.env` file (referencing Phase 20's `.env.example` structure) consumed consistently across all services.
- Add a `Makefile` (or `scripts/dev.sh`) with real, working commands: `make up`, `make down`, `make migrate` (runs `alembic upgrade head` inside the `api` container), `make seed` (runs a dev seed script), `make logs`, `make test` (runs backend+frontend test suites inside/against the compose stack).
- Ensure the compose stack, once up, allows a real end-to-end manual smoke test: log in via GitHub OAuth (using real or documented sandbox GitHub App credentials), trigger a scan, and see results in the frontend.

## Architecture Rules
- Compose file is strictly for local development/staging-like orchestration — it must not be the mechanism used for production deployment (Kubernetes, Phase 27, is production) though it should mirror production's logical topology closely enough to catch integration issues early.

## Coding Rules
- `docker-compose.yml` uses the Compose Specification (no obsolete `version:` key ambiguity — use current schema conventions), named volumes for all persistent data, and a dedicated bridge network.

## Folder Scope
- `docker-compose.yml`
- `Makefile` (or `scripts/dev.sh`)
- `.env.example` (verified/extended for compose-specific variables, e.g., exposed host ports).

## Files Allowed to Modify
- All files under folder scope; `backend/Dockerfile`/`frontend/Dockerfile` only if a genuinely necessary small adjustment is needed for local dev ergonomics (e.g., a dev-stage target), clearly justified.

## Files Forbidden to Modify
- Application source code behavior (this phase is orchestration only).

## Implementation Details
- `postgres` service healthcheck: `pg_isready` based; `redis` healthcheck: `redis-cli ping`; `api` healthcheck: reuses the real Phase 5/24 `/health` endpoint via `curl`.
- `mailhog` exposed on its web UI port so developers can visually verify Phase 17 email notifications during local testing.
- Volume for Postgres data named clearly (`ai_code_review_pgdata`) to avoid collisions with other projects on a shared dev machine.
- `Makefile` `migrate`/`seed` targets run via `docker compose exec api ...` so they execute inside the correctly-configured container environment, not against the host's possibly-different Python environment.

## Edge Cases
- Fresh `make up` on a machine with no prior state must bootstrap correctly (migrations run, seed data present) without manual intervention beyond the documented steps.
- Port conflicts with commonly-already-running local services (5432/6379) — document override instructions via `.env` port variables.

## Security Requirements
- No real production secrets ever placed in the committed `docker-compose.yml`/`.env.example` — only clearly-fake local-dev values (e.g., a local-only Postgres password), with real secrets (GitHub App, Anthropic API key) left for the developer to supply in their own untracked `.env`.

## Performance Requirements
- `make up` cold-start time documented (e.g., under 3 minutes including image build) as a developer-experience target.

## Testing
- A documented, scripted smoke test (`scripts/compose-smoke-test.sh`) that runs `make up`, waits for all healthchecks to pass, hits the `/health` endpoint, and runs `make down` — usable both by developers and potentially wired into CI (Phase 26) as a sanity check of the compose topology itself.

## Documentation
- Update root `README.md` "Local Development" section with the exact `make`/`docker compose` commands, prerequisites (Docker, Docker Compose version), and a troubleshooting section (port conflicts, healthcheck failures).
- `docs/deployment/local-development.md`: full service topology diagram (Mermaid), volume/network reference, Makefile command reference.

## Definition of Done
- `make up` brings up a fully healthy stack from a clean checkout; `make migrate && make seed` populates real usable data; the frontend is reachable and functional against the real backend.
- `scripts/compose-smoke-test.sh` passes.

## Git Commit
feat(compose): implement full local-development Docker Compose stack with healthchecks and Makefile workflow

## Branch Name
feature/phase-25-docker-compose

## PR Title
Phase 25: Docker Compose — One-Command Local Full-Stack Environment

## PR Description
This PR implements the local-development Docker Compose stack wiring the API, worker, beat, frontend, Postgres, Redis, and Mailhog (for email verification) with proper health-check-gated service dependencies, plus a Makefile providing `up`/`down`/`migrate`/`seed`/`test` workflows. A scripted smoke test verifies the full stack comes up healthy from a clean checkout. Reviewers should run `make up` on a clean machine and confirm the documented cold-start time and manual OAuth-login-to-scan-results smoke test both succeed.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 26 — CI/CD

## Act as
A Senior DevOps Engineer specializing in GitHub Actions pipelines for multi-service monorepos.

## Objective
Implement a complete CI/CD pipeline using GitHub Actions: lint, type-check, unit tests, integration tests, E2E tests, Docker image builds, and a documented deployment trigger, running on every PR and on merge to main.

## Business Requirements
- No code reaches `main`/production without passing the full quality gate (lint, types, all test tiers) automatically, per the "never skip tests" constraint governing this entire project.

## Technical Requirements
- Implement `.github/workflows/backend-ci.yml`: on PR/push — `poetry install`, `ruff check`, `black --check`, `mypy --strict`, `import-linter` (Phase 4 dependency-direction check), `pytest tests/unit --cov --cov-fail-under=<threshold>` (Phase 21 threshold), `pytest tests/integration` (Phase 22, spinning up real Postgres/Redis via GitHub Actions service containers or testcontainers).
- Implement `.github/workflows/frontend-ci.yml`: on PR/push — `npm ci`, `npm run lint`, `npm run typecheck`, `npm run test` (Phase 21/14/15 unit/component tests with coverage), `npm run build` (verifying the production build succeeds).
- Implement `.github/workflows/e2e-ci.yml`: on PR (or on a documented subset of trigger conditions, e.g., label-gated or merge-queue-only if full E2E is too slow for every PR — decide and document explicitly) — brings up the Phase 25 compose stack (or a CI-specific equivalent), runs the Phase 23 Playwright suite, uploads test reports/traces as artifacts on failure.
- Implement `.github/workflows/docker-build.yml`: on merge to `main` (and on tags) — builds and pushes the Phase 24 images to a container registry (GitHub Container Registry, using `GITHUB_TOKEN`/documented registry credentials), tagged with both `latest` (for main) and the git SHA/semantic version tag.
- Implement branch protection documentation (`docs/deployment/branch-protection.md`) specifying required status checks before merge (all workflows above must pass).
- Cache dependencies appropriately (`actions/cache` for Poetry's venv/pip cache and npm's cache) to keep CI runtime reasonable.

## Architecture Rules
- Each workflow is scoped to only the paths relevant to it (`paths:` filters, e.g., frontend CI doesn't run on backend-only changes) to keep CI fast and avoid unnecessary noise, while a combined "required checks" set still gates merges appropriately.
- Secrets (registry credentials, any CI-only test secrets) are stored as GitHub Actions encrypted secrets, never committed, and referenced via `${{ secrets.* }}` only.

## Coding Rules
- Workflow YAML follows consistent naming/job-structure conventions across all workflow files; reusable steps factored into a composite action (`.github/actions/setup-backend/action.yml`, `.github/actions/setup-frontend/action.yml`) rather than duplicated verbatim across files.

## Folder Scope
- `.github/workflows/`
- `.github/actions/`
- `docs/deployment/branch-protection.md`

## Files Allowed to Modify
- All files under folder scope.

## Files Forbidden to Modify
- Application source code (this phase wires existing quality gates into automation, it does not change behavior).

## Implementation Details
- Backend CI uses GitHub Actions Postgres/Redis service containers with correctly configured healthchecks (`options: --health-cmd pg_isready ...`) for the integration-test job.
- Coverage reports uploaded as workflow artifacts (and optionally to a coverage-tracking service, documented as an optional future enhancement — YAGNI beyond artifact upload for now unless a specific service is already chosen).
- Docker build workflow uses `docker/build-push-action` with layer caching (`cache-from`/`cache-to` against the registry) to keep rebuild times reasonable, reusing Phase 24's Dockerfiles unchanged.
- A required "all-checks" status (e.g., a lightweight final job depending on all others via `needs:`) simplifies branch-protection configuration to a single required check if desired — document the trade-off vs. requiring each job individually.

## Edge Cases
- A PR that only touches `docs/` should not require the full backend/frontend/E2E suites to pass (path-filtered), while still requiring at minimum a basic sanity check (e.g., markdown lint, optional) — document this explicitly rather than silently skipping all checks.
- Flaky E2E tests — document a retry policy (Playwright's built-in retry configuration, e.g., 1 retry in CI) rather than simply disabling failing tests.

## Security Requirements
- No secret is ever printed in workflow logs (GitHub Actions automatically masks registered secrets; verify no secret is manually echoed anywhere).
- Third-party GitHub Actions used are pinned to a specific commit SHA (not a mutable tag) where feasible, per supply-chain-security best practice, documented as the chosen policy.

## Performance Requirements
- Documented target total CI runtime per workflow (e.g., backend CI under 8 minutes, frontend CI under 5 minutes, E2E under 12 minutes) achieved via caching and path-filtering; report actual achieved runtimes in the PR description.

## Testing
- (This entire phase wires existing tests into automation.) Deliverable: all workflows pass on this PR itself (dogfooding — the PR that introduces CI must itself go green under the new CI it defines).

## Documentation
- `docs/deployment/ci-cd-pipeline.md`: workflow inventory (trigger, jobs, what each verifies), caching strategy, branch-protection required-checks list, flaky-test retry policy.
- `docs/deployment/branch-protection.md` as specified above.

## Definition of Done
- All four workflows exist, pass on this PR, and correctly path-filter/trigger as documented.
- Branch protection documentation matches the actual configured required checks (configure the checks in the repository as part of this phase if the assistant has repo-admin capability, otherwise clearly document the manual step for a human admin to complete).

## Git Commit
feat(ci): implement GitHub Actions pipelines for backend, frontend, E2E, and Docker image publishing

## Branch Name
feature/phase-26-ci-cd

## PR Title
Phase 26: CI/CD — Full Automated Quality Gate and Image Publishing Pipeline

## PR Description
This PR implements the complete CI/CD automation: path-filtered backend CI (lint/type-check/import-linter/unit+integration tests with coverage enforcement), frontend CI (lint/type-check/unit+component tests/build), a Playwright E2E workflow against a full compose stack, and a Docker build-and-push workflow to the container registry on merge to main. Branch-protection requirements are documented to match the configured required checks. Reviewers should confirm this PR itself passes all newly-introduced workflows and that documented CI runtimes are reasonable.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 27 — Deployment

## Act as
A Senior DevOps/Platform Engineer specializing in Kubernetes-based production deployment for SaaS platforms.

## Objective
Implement production deployment manifests/configuration (Kubernetes) for the API, worker, beat, and frontend services, plus managed-database/cache connectivity, secrets management, and a documented, repeatable deployment procedure.

## Business Requirements
- The platform must be deployable to a real production Kubernetes cluster with proper scaling, health-based self-healing, secret management, and zero-downtime rolling updates.

## Technical Requirements
- Implement `infra/k8s/base/` (Kustomize base) manifests: `api-deployment.yaml` (using the Phase 24/26 published image, resource requests/limits, liveness/readiness probes against the real `/health` endpoint), `api-service.yaml`, `worker-deployment.yaml` (Celery worker, separately scalable from `api`), `beat-deployment.yaml` (single-replica Celery Beat, using a leader-election or single-replica-guaranteed strategy to avoid duplicate schedules), `frontend-deployment.yaml` + `frontend-service.yaml`, `ingress.yaml` (routing frontend and `/api` paths appropriately, TLS via cert-manager annotations), `hpa.yaml` (Horizontal Pod Autoscaler for `api`/`worker` based on CPU/queue-depth-driven custom metrics if available, documented if custom-metrics adapter isn't in scope for v1).
- Implement `infra/k8s/overlays/staging/` and `infra/k8s/overlays/production/` Kustomize overlays adjusting replica counts, resource limits, and environment-specific config/secret references per environment.
- Implement secrets management integration: Kubernetes `Secret` objects populated via a documented external-secrets approach (e.g., External Secrets Operator pulling from a cloud secrets manager, or sealed-secrets) — never plaintext secrets committed to the `infra/` directory.
- Document managed-service assumptions (production Postgres/Redis are managed services, e.g., RDS/ElastiCache or equivalent, not run as in-cluster StatefulSets for production) with connection-string wiring via the Phase 20 `Settings`.
- Implement a documented deployment runbook (`docs/deployment/deployment-runbook.md`): pre-deploy checklist, deploy command sequence (`kubectl apply -k infra/k8s/overlays/production`), post-deploy verification (health checks, smoke test), and rollback procedure (`kubectl rollout undo`).

## Architecture Rules
- Kustomize base/overlay structure ensures staging and production share the same manifest logic, differing only in explicitly-declared overlay patches — no manifest duplication/drift between environments.
- `beat` runs as exactly one replica by design (documented explicitly, with a note on the operational risk of manual scaling and the mitigation — e.g., `redbeat` for distributed-safe scheduling as a documented future enhancement if single-replica is deemed a v1 acceptable risk).

## Coding Rules
- All YAML manifests use consistent labeling (`app.kubernetes.io/name`, `app.kubernetes.io/component`, `app.kubernetes.io/part-of`) for observability/tooling compatibility.

## Folder Scope
- `infra/k8s/base/`
- `infra/k8s/overlays/staging/`
- `infra/k8s/overlays/production/`
- `docs/deployment/deployment-runbook.md`

## Files Allowed to Modify
- All files under folder scope.

## Files Forbidden to Modify
- Application source code (this phase is deployment configuration only).

## Implementation Details
- Liveness probe hits `/api/v1/health` with a tolerant failure threshold (avoid killing pods on transient DB blips already handled at the app level); readiness probe similarly checks real dependency health before routing traffic to a new pod.
- Rolling update strategy (`maxUnavailable`/`maxSurge`) configured for zero-downtime deploys of the `api`/`frontend` deployments.
- Resource requests/limits set to realistic, documented values per the Phase 2 capacity plan tiers, with a note that these should be tuned based on real production metrics (Phase 28) rather than guessed indefinitely.

## Edge Cases
- Database migration must run as a distinct step (a Kubernetes `Job`, `infra/k8s/base/migration-job.yaml`, running `alembic upgrade head` against the target environment) executed before the rolling update of `api` pods that depend on the new schema — documented explicitly in the deployment runbook's ordering.
- A failed deploy (new image crash-looping) must be caught by readiness probes preventing traffic shift, and the runbook's rollback procedure must be tested/documented, not merely assumed to work.

## Security Requirements
- No secret ever committed in plaintext to `infra/k8s/` — verified by a repository scan (can reuse/extend a pre-commit or CI secret-scanning step).
- Ingress enforces TLS; internal service-to-service traffic documented with the cluster's network-policy assumptions (e.g., namespace isolation) noted even if full NetworkPolicy authoring is deferred to Phase 29.

## Performance Requirements
- HPA thresholds documented with rationale tied to the Phase 2 capacity plan; resource requests sized to avoid both over-provisioning cost and under-provisioning throttling.

## Testing
- Manifests validated via `kubectl apply --dry-run=server` (or `kustomize build | kubeval`/`kubeconform`) as part of this phase's verification, and ideally wired as an additional CI check (documented as a Phase 26 follow-up if not added directly here).
- A staging deployment is performed as part of this phase's verification (documented steps and outcome) confirming the full stack comes up healthy in a real (or realistic sandbox) Kubernetes environment.

## Documentation
- `docs/deployment/deployment-runbook.md` as specified, plus `docs/deployment/kubernetes-architecture.md` (manifest inventory, Kustomize overlay diagram, secrets-management approach, HPA configuration rationale).

## Definition of Done
- Kustomize builds (`kustomize build infra/k8s/overlays/staging`) produce valid manifests that pass dry-run validation.
- A real or realistic staging deployment succeeds and passes post-deploy health verification per the runbook.
- No plaintext secret exists anywhere under `infra/`.

## Git Commit
feat(deployment): implement Kubernetes manifests, Kustomize overlays, migration job, and deployment runbook

## Branch Name
feature/phase-27-deployment

## PR Title
Phase 27: Deployment — Kubernetes Manifests, Kustomize Overlays, and Production Runbook

## PR Description
This PR implements production Kubernetes deployment configuration via a Kustomize base/overlay structure for the API, worker, beat, and frontend services, an explicit database-migration Job with documented deploy ordering, health-probe-gated rolling updates, HPA configuration tied to the Phase 2 capacity plan, and a documented deploy/rollback runbook. No plaintext secrets exist anywhere in `infra/`. Reviewers should verify manifests pass dry-run validation and that a staging deployment (documented in this PR) completed successfully with all health checks green.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 28 — Monitoring

## Act as
A Senior Site Reliability Engineer specializing in Prometheus/Grafana observability for Kubernetes-deployed services.

## Objective
Implement production monitoring: application and business metrics instrumentation (Prometheus), dashboards (Grafana), and alerting rules covering the platform's SLAs from Phase 1/2.

## Business Requirements
- Operators must be able to observe real-time system health, review-job throughput/latency, error rates, and be alerted proactively before SLA breaches, per Phase 1/2 NFRs.

## Technical Requirements
- Instrument the backend with `prometheus-fastapi-instrumentator` (or equivalent): standard HTTP metrics (request count/latency/status by route) exposed at `GET /metrics`.
- Implement custom business metrics (`backend/src/app/infrastructure/monitoring/metrics.py`): `review_jobs_total{status}` (Counter), `review_job_duration_seconds` (Histogram, by stage: scan/static_analysis/ai_review/report), `findings_total{severity,source}` (Counter), `github_api_rate_limit_remaining` (Gauge), `ai_review_tokens_used_total` (Counter), `notification_delivery_total{channel,status}` (Counter) — wired into the relevant application services/Celery tasks from Phases 9–17 as real, live-updating instrumentation (not decorative/unused metric definitions).
- Implement Celery worker metrics export (`celery-prometheus-exporter` or equivalent) covering queue depth, task success/failure counts, task duration per queue (Phase 16's queue-per-stage routing).
- Implement `infra/monitoring/prometheus/prometheus.yml` scrape configuration (or a `ServiceMonitor` CRD if using the Prometheus Operator in the Phase 27 cluster) targeting the API and worker `/metrics` endpoints.
- Implement Grafana dashboards as code (`infra/monitoring/grafana/dashboards/*.json`): "Platform Overview" (request rates, error rates, latency percentiles), "Review Pipeline" (job throughput, per-stage duration, queue depth), "AI Usage & Cost" (token usage trends), "Business Metrics" (findings by severity trend, notification delivery success rate).
- Implement Alertmanager rules (`infra/monitoring/alerts/rules.yml`): high error rate, p95 latency breach (tied to Phase 1/2 SLA numbers), review-job queue depth exceeding threshold (backpressure warning), Celery worker down, AI review failure-rate spike, disk/DB-connection-pool exhaustion warnings.

## Architecture Rules
- Metric instrumentation is added at the application-service/task boundary (a thin, explicit call, e.g., `metrics.review_jobs_total.labels(status="completed").inc()`) — never inferred indirectly from logs; metrics and logs (Phase 18) are complementary, not duplicative substitutes for each other.
- Dashboard/alert definitions are version-controlled as code (JSON/YAML in `infra/monitoring/`) — not manually clicked together in the Grafana UI without a corresponding committed source of truth.

## Coding Rules
- Full type hints on the metrics module; metric names/labels follow Prometheus naming conventions (`_total` suffix for counters, `_seconds` for durations, low-cardinality labels only — explicitly avoid using unbounded values like raw `repository_id`/`job_id` as metric labels, which would cause cardinality explosion; use them in logs/traces instead, per Phase 18).

## Folder Scope
- `backend/src/app/infrastructure/monitoring/`
- `infra/monitoring/prometheus/`
- `infra/monitoring/grafana/dashboards/`
- `infra/monitoring/alerts/`

## Files Allowed to Modify
- All files under folder scope; targeted instrumentation call-sites added inside existing Phase 9–17 services/tasks (metric-emission calls only, no business-logic changes).

## Files Forbidden to Modify
- Business logic behavior of any prior phase (this phase only adds observation, it must not change outcomes).

## Implementation Details
- `/metrics` endpoint is unauthenticated-but-network-restricted (documented as an internal-only endpoint via Kubernetes NetworkPolicy/ingress exclusion, not exposed publicly) or protected via a simple internal-only auth mechanism if the cluster topology requires it — decide and document explicitly.
- SLA-tied alert thresholds pull the exact numeric targets from `docs/design/capacity-plan.md` (Phase 2) so alerting and documented SLAs never silently diverge.
- Grafana dashboard JSON includes template variables (e.g., environment, time range) for reuse across staging/production.

## Edge Cases
- Metric emission itself must never throw/break the request or task it's instrumenting (wrap metric calls defensively, though in practice the Prometheus client library is safe by design — document this assumption).
- High-cardinality label misuse caught during review (explicit check: no label is a raw UUID/free-text string).

## Security Requirements
- `/metrics` endpoint does not leak sensitive business data (only aggregate counts/histograms, never individual finding content or user PII).
- Access to Grafana/Prometheus/Alertmanager UIs is restricted to authorized operators (documented access-control approach, e.g., behind the cluster's existing auth proxy/SSO — full IAM setup may be organization-specific and is documented as an infra prerequisite rather than re-implemented here).

## Performance Requirements
- Metrics collection overhead is negligible (Prometheus client library's standard low-overhead design); scrape interval documented (e.g., 15s) balancing granularity vs. storage cost.

## Testing
- Unit tests verifying each business metric is correctly incremented/observed when the corresponding application-service/task code path executes (using the Prometheus client's test registry to assert on recorded values).
- A local verification (via the Phase 25 compose stack extended with a local Prometheus/Grafana, or a documented manual check against a real cluster) confirming `/metrics` exposes the expected metric names and dashboards render real data.

## Documentation
- `docs/architecture/monitoring-and-alerting.md`: full metric catalogue (name, type, labels, meaning, which phase/component emits it), dashboard inventory with screenshots/descriptions, alert-rule table (condition, threshold, tied SLA reference, severity, runbook link for on-call response).

## Definition of Done
- All listed business metrics are live and verifiably incrementing against real test scenarios.
- Dashboards render correctly against real metric data.
- Alert rules are version-controlled and reference the exact Phase 2 SLA numbers.

## Git Commit
feat(monitoring): implement Prometheus metrics instrumentation, Grafana dashboards, and SLA-tied alerting rules

## Branch Name
feature/phase-28-monitoring

## PR Title
Phase 28: Monitoring — Prometheus Metrics, Grafana Dashboards, and Alerting

## PR Description
This PR implements full production observability: HTTP and custom business-metric instrumentation (review-job throughput/duration, findings counts, AI token usage, notification delivery) exposed via Prometheus, Celery worker metrics export, version-controlled Grafana dashboards, and Alertmanager rules whose thresholds are tied directly to the Phase 2 documented SLA numbers. Reviewers should verify no high-cardinality labels are used and that `/metrics` exposes no sensitive business data.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 29 — Security Audit

## Act as
A Senior Application Security Engineer performing a pre-release security audit of an enterprise SaaS platform.

## Objective
Perform and remediate a comprehensive security audit across the entire platform built in Phases 1–28: dependency vulnerabilities, static application security testing (SAST) of the platform's own code, secrets scanning, access-control verification, and a documented threat model.

## Business Requirements
- The platform must meet enterprise customers' security expectations (SOC2-readiness posture per Phase 1 NFRs) before general availability.

## Technical Requirements
- Run and remediate findings from dependency vulnerability scanning: `pip-audit`/`safety` (backend), `npm audit` (frontend), integrated as a new `.github/workflows/security-scan.yml` CI job (extending Phase 26) failing the build on new critical/high vulnerabilities.
- Run the platform's own Phase 10 static-analysis engine (dogfooding) — `bandit`, `semgrep` (with the security rule packs), `eslint-plugin-security` — against the platform's own backend/frontend source, and remediate all critical/high findings.
- Run a secrets-scanning tool (`gitleaks` or `trufflehog`) across the full Git history, not just the current tree, remediating (and rotating, if any real secret is ever found to have been committed) any discovered leakage; wire as a CI job.
- Produce `docs/security/threat-model.md`: a STRIDE-based threat model covering the major trust boundaries identified across the system design (Phase 2) — webhook ingestion, AI-provider data flow, GitHub token handling, multi-tenant data isolation, admin/RBAC privilege escalation paths — with identified mitigations cross-referenced to the phase that implements each mitigation.
- Perform a manual access-control review: re-verify (via targeted new tests if gaps are found) that every API endpoint introduced across Phases 7–17 correctly enforces authentication and the least-privilege role required, closing any gap discovered.
- Review and harden HTTP security headers (`Strict-Transport-Security`, `X-Content-Type-Options`, `Content-Security-Policy`, `X-Frame-Options`) on both the API responses and the frontend's served assets (Phase 24's Nginx config).
- Document a responsible-disclosure/security-contact policy (`SECURITY.md`).

## Architecture Rules
- Any remediation must respect the existing Clean Architecture layering (Phase 3) — a security fix is not an excuse to bypass layering (e.g., a quick RBAC patch still goes through the proper `require_role` dependency mechanism from Phase 7, not an ad-hoc inline check).

## Coding Rules
- Remediation code follows the same coding standards (type hints, PEP8/ESLint, tests) as all prior phases — security fixes are not exempted from quality bar.

## Folder Scope
- `.github/workflows/security-scan.yml`
- `docs/security/`
- `SECURITY.md`
- Targeted remediation edits across any file where a real vulnerability/gap is found (fully enumerated in the PR description).

## Files Allowed to Modify
- All files under folder scope; any production file where a genuine, specifically-identified security issue requires a fix, each such change individually justified and linked to its audit finding.

## Files Forbidden to Modify
- No blanket rewrite of unrelated code "while we're in there" — every change in this phase must trace to a specific, named audit finding.

## Implementation Details
- Dependency-scan CI job runs on a schedule (e.g., daily/weekly cron) in addition to per-PR, to catch newly-disclosed CVEs in already-approved dependencies.
- Threat model documents each trust boundary with: assets, threats (STRIDE categories), existing mitigations (with phase references), residual risk rating, and any newly-added mitigation from this phase.
- Security headers implemented via a small FastAPI middleware (`SecurityHeadersMiddleware`) and the Phase 24 Nginx config, with a documented `Content-Security-Policy` appropriate to the actual frontend's script/style sources (no overly permissive wildcard CSP).

## Edge Cases
- A dependency vulnerability with no available patched version yet — documented as an accepted, time-bound risk with a tracked follow-up (not silently ignored or the scan disabled to make it pass).
- A discovered access-control gap in an already-shipped endpoint — fixed with a regression test proving the previously-possible unauthorized access is now denied.

## Security Requirements
- (This entire phase is security requirements.) Every critical/high finding from dependency scanning, SAST dogfooding, and secrets scanning is either remediated or explicitly risk-accepted with documented justification and owner/timeline.
- No real secret is found in Git history; if one ever is, it must be rotated immediately and the finding documented (even though, per this project's other phases, secrets should never have been committed in the first place).

## Performance Requirements
- Security-scan CI jobs run within a reasonable time budget (documented) and don't block every PR unnecessarily (e.g., full dependency-audit can run on a schedule + on `main` merges, with a lighter check on every PR — decide and document explicitly, mirroring Phase 26's path-filtering philosophy).

## Testing
- Regression tests for every access-control gap discovered and fixed.
- A CI job proving the security-scan pipeline itself correctly fails on a deliberately-introduced test vulnerability (a controlled, temporary test case demonstrating the gate works, removed after verification) — document this verification step in the PR rather than leaving a permanent intentionally-vulnerable fixture in the codebase.

## Documentation
- `docs/security/threat-model.md`, `docs/security/audit-findings-and-remediation.md` (full findings log: finding, severity, status, remediation, date), `SECURITY.md`.

## Definition of Done
- No unremediated critical/high dependency, SAST, or secrets-scanning finding remains without an explicit, documented, time-bound risk acceptance.
- Every access-control gap found is closed with a passing regression test.
- Threat model covers every major trust boundary with mitigations cross-referenced to implementing phases.

## Git Commit
fix(security): remediate dependency/SAST/secrets findings, harden security headers, and publish threat model

## Branch Name
security/phase-29-security-audit

## PR Title
Phase 29: Security Audit — Vulnerability Remediation, Threat Model, and Hardening

## PR Description
This PR performs a full pre-release security audit: dependency vulnerability scanning (pip-audit/npm audit) wired into CI, SAST dogfooding of the platform's own code using its own Phase 10 static-analysis engine, full Git-history secrets scanning, a STRIDE-based threat model covering all major trust boundaries, a manual access-control re-verification across every endpoint since Phase 7, and hardened HTTP security headers. Every finding is either remediated (with a regression test where applicable) or explicitly risk-accepted with documented justification. Reviewers should review `docs/security/audit-findings-and-remediation.md` in full before approving.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 30 — Performance Optimization

## Act as
A Senior Performance Engineer specializing in database query optimization, caching strategy, and load testing for high-throughput backend systems.

## Objective
Load-test the platform against the Phase 1/2 SLA targets, identify real bottlenecks, and implement measured, justified performance optimizations (query tuning, caching, connection-pool tuning, task-concurrency tuning) — no speculative optimization without a measured bottleneck.

## Business Requirements
- The platform must demonstrably meet its documented SLAs (Phase 1 NFRs, Phase 2 capacity plan) under realistic load before general availability.

## Technical Requirements
- Implement `infra/loadtest/` using `k6` or Locust: realistic load scenarios covering the Dashboard API (Phase 13) read-heavy traffic, webhook ingestion burst traffic (Phase 8), and concurrent review-job throughput (Phase 16) at each of the Phase 2 capacity tiers (Small/Medium/Large).
- Run baseline load tests, capture real metrics (via the Phase 28 Prometheus/Grafana stack) — p50/p95/p99 latency, error rate, DB connection-pool saturation, queue depth under load — and document baseline results in `docs/performance/baseline-results.md`.
- Identify the top real bottlenecks from baseline results (e.g., a specific dashboard aggregate query, N+1 query pattern, insufficient connection-pool size, insufficient worker concurrency) and implement targeted fixes: add/adjust database indexes (new Alembic migration if needed, with `EXPLAIN ANALYZE` before/after evidence), introduce Redis caching for genuinely expensive/frequently-repeated read queries (e.g., organization dashboard summary) with a sensible TTL and explicit cache-invalidation strategy on relevant writes, tune SQLAlchemy eager-loading (`selectinload`/`joinedload`) to eliminate confirmed N+1 patterns, tune DB pool size/Celery worker concurrency per queue based on observed saturation.
- Re-run load tests after each optimization and document before/after measurements in `docs/performance/optimization-results.md` — every change must show measured improvement, not just theoretical justification.

## Architecture Rules
- Caching is introduced only at the repository/application-service boundary (a `CacheAsidePort`-style interface, or a decorator on specific read-repository methods) — never bypassing the Repository Pattern (Phase 3) by caching raw SQL results ad hoc inside a router.
- Any query/index change goes through a proper Alembic migration (Phase 6 conventions), never a manual out-of-band DB change.

## Coding Rules
- Full type hints on any new caching wrapper/decorator; cache keys are explicit, namespaced, and documented (e.g., `dashboard:org_summary:{org_id}`), with invalidation triggered from the specific write-path application services (Phase 13/16/17) that change the underlying data — not left to TTL expiry alone where staleness would be user-visible/confusing.

## Folder Scope
- `infra/loadtest/`
- `docs/performance/`
- Targeted edits to specific queries/repositories/caching wrappers/Celery/DB-pool configuration where a bottleneck is measured and documented.

## Files Allowed to Modify
- All files under folder scope; any specific file where a measured bottleneck is found and fixed, each change linked to its before/after measurement in the PR description.

## Files Forbidden to Modify
- No speculative optimization of code that wasn't shown to be a bottleneck by the load tests (avoid unjustified complexity per YAGNI).

## Implementation Details
- Load-test scenarios parameterized by capacity tier (Small/Medium/Large) matching Phase 2's defined targets exactly, so pass/fail criteria are objective and pre-agreed rather than decided after the fact.
- Cache invalidation for the dashboard summary cache triggers explicitly whenever a `review_job` completes or a `finding.status` changes for the affected organization (call the cache-invalidation method directly from those application services, not via a fragile TTL-only assumption).
- Connection-pool and Celery-concurrency tuning changes are made via the Phase 20 `Settings` (config-driven), not hardcoded, so they can be further tuned per-environment without code changes.

## Edge Cases
- Cache staleness immediately after a write — verified by a test asserting the dashboard summary reflects a just-completed review job's results without waiting for TTL expiry (invalidation works, not just TTL).
- Load test itself must not corrupt real data — run against an isolated load-test environment/database, never against production or shared staging data, documented explicitly.

## Security Requirements
- Load-testing traffic/tools are not exposed to or run against production; load-test environment credentials are separate, low-privilege, and clearly scoped.
- Cached data respects the same tenant-isolation rules as the underlying query (cache keys are always organization-scoped, never a global unscoped cache that could leak cross-tenant data) — verified by a test.

## Performance Requirements
- (This entire phase is performance requirements.) Final load-test run must meet or exceed the exact Phase 1/2 documented SLA numbers at each capacity tier, with results documented and reproducible.

## Testing
- Unit/integration tests for the new caching layer: cache hit/miss behavior, correct invalidation on the relevant write paths, tenant-scoped key correctness.
- A regression test (or documented repeatable load-test run) proving the specific bottleneck fixed in this phase no longer reproduces the prior slow behavior (e.g., a query-count assertion proving an N+1 pattern is gone, using SQLAlchemy's query-counting test utilities).

## Documentation
- `docs/performance/baseline-results.md`, `docs/performance/optimization-results.md` (before/after per change, with `EXPLAIN ANALYZE` output where relevant), `docs/performance/caching-strategy.md` (cache key catalogue, TTLs, invalidation triggers).

## Definition of Done
- Documented load-test results meet every Phase 1/2 SLA target at all three capacity tiers.
- Every optimization made in this phase is backed by a measured before/after result, not speculation.
- Caching correctness (tenant isolation, invalidation) verified by tests.

## Git Commit
perf(optimization): implement measured query/index/caching/concurrency optimizations validated against SLA load tests

## Branch Name
perf/phase-30-performance-optimization

## PR Title
Phase 30: Performance Optimization — Load-Tested, Measured Bottleneck Remediation

## PR Description
This PR implements k6/Locust load tests at every Phase 2 capacity tier, documents real baseline measurements, and applies targeted, measured optimizations (index tuning, N+1 elimination via eager loading, tenant-scoped Redis caching with explicit invalidation on write, DB pool/Celery concurrency tuning) — each backed by before/after evidence rather than speculation. Reviewers should confirm the final load-test results in `docs/performance/optimization-results.md` meet every documented Phase 1/2 SLA target and that cache invalidation/tenant-isolation tests pass.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 31 — Documentation

## Act as
A Senior Technical Writer and Staff Software Engineer specializing in developer- and operator-facing documentation for enterprise platforms.

## Objective
Consolidate, complete, and polish all project documentation into a coherent, navigable documentation set: architecture, API reference, operations runbooks, and end-user guides — ensuring everything produced across Phases 1–30 is accurate, current, and cross-linked.

## Business Requirements
- New engineers, operators, and customers must each be able to find accurate, complete documentation for their needs without reverse-engineering the codebase.

## Technical Requirements
- Audit every `docs/` file produced in Phases 1–30 for accuracy against the final state of the codebase (things drift during iterative development — this phase corrects any drift found, e.g., a config variable renamed since Phase 20 but not updated in Phase 20's own doc).
- Produce `docs/README.md` as a documentation index/table-of-contents linking to every section (Requirements, Design, Architecture, API, Testing, Deployment, Security, Performance) with a one-line description each.
- Generate/finalize a full OpenAPI-driven API reference (ensure every FastAPI router from Phases 7–19 has complete `summary`/`description`/`response_model` documentation so the auto-generated OpenAPI schema, served at `/docs`/`/redoc`, is genuinely useful) and export a static copy to `docs/api/openapi.json` for external reference.
- Produce `docs/user-guide/`: end-user-facing guides (non-engineer audience) — "Getting Started" (installing the GitHub App, first scan), "Understanding Your Dashboard", "Managing Notification Preferences", "Interpreting Findings and Severity Levels" — written in plain, non-technical language with real (redacted where needed) screenshots or described UI walkthroughs.
- Produce `docs/operations/on-call-runbook.md`: consolidates the Phase 27/28/29 deployment/monitoring/security material into a single practical on-call reference — common alert → likely cause → remediation-steps mapping, escalation policy.
- Update the root `README.md` to be a polished project entry point: badges (CI status, license), quick overview, architecture diagram embed, links into `docs/README.md`, contribution guidelines pointer.
- Produce `CONTRIBUTING.md`: coding standards recap (Phase 3), branch/PR/commit conventions used throughout this entire prompt library, how to run the full test suite locally, how to propose an ADR.

## Architecture Rules
- Documentation structure mirrors the actual codebase/architecture layering (Phase 3) so navigation is intuitive to someone who already understands the system design.

## Coding Rules
- N/A (documentation-focused), but any code-level docstrings found missing/stale during the audit (particularly on public application-service methods and domain entities) are added/corrected as part of this phase's scope, following the Phase 3 coding-standards' documented docstring format.

## Folder Scope
- `docs/` (full audit and reorganization as needed)
- Root `README.md`, `CONTRIBUTING.md`, `SECURITY.md` (cross-link verification)
- Targeted docstring additions across `backend/src/app/` and `frontend/src/` where missing/stale.

## Files Allowed to Modify
- All `docs/*` files, root-level documentation files, and docstring-only edits to source files (no behavior changes).

## Files Forbidden to Modify
- Any source-code behavior/logic (docstring-only changes permitted, verified by diff review showing no logic changes).

## Implementation Details
- Documentation audit produces a tracked list (`docs/documentation-audit-log.md`) of every inaccuracy found and corrected, so the review can verify completeness rather than trusting an unverifiable "everything's fine now" claim.
- OpenAPI schema export validated against the live running app (`/openapi.json` fetched from a locally-running instance, saved to `docs/api/openapi.json`) rather than hand-written, guaranteeing it's genuinely in sync with the real API.
- User-guide screenshots/walkthroughs reference the real Phase 14/15 frontend UI (described precisely enough to regenerate real screenshots against a running instance, since this prompt library doesn't itself capture live images) — the prompt to Claude Code should direct it to capture real screenshots from the running local stack if the environment allows, or clearly placeholder-flag exact capture instructions if it cannot, never fabricate a description of a UI element that doesn't exist.

## Edge Cases
- Any documentation referencing a feature explicitly deferred/out-of-scope (e.g., digest-mode notifications from Phase 17, SARIF export from Phase 12) is clearly labeled "planned/future" rather than implying it already exists.

## Security Requirements
- Documentation must not include any real secret, real customer data, or internal infrastructure detail (IP addresses, internal hostnames) that shouldn't be public if `docs/` is ever published externally — audit for this explicitly.

## Performance Requirements
- N/A for this phase.

## Testing
- A documentation-link-check (e.g., a simple script verifying no internal `docs/` cross-reference is broken) run as part of this phase's verification, ideally wired as an additional lightweight CI job.
- Docstring coverage check (e.g., `pydocstyle`/`interrogate` for Python) run and any newly-surfaced gaps closed.

## Documentation
- (This entire phase is documentation.) Deliverables as listed in Technical Requirements above.

## Definition of Done
- `docs/documentation-audit-log.md` shows every drift/inaccuracy found across Phases 1–30 has been corrected.
- Link-check and docstring-coverage checks pass.
- A new engineer or operator can navigate from `docs/README.md` to any needed material without dead ends.

## Git Commit
docs(consolidation): audit and finalize architecture, API, operations, and user-facing documentation

## Branch Name
docs/phase-31-documentation

## PR Title
Phase 31: Documentation — Full Audit, API Reference, User Guides, and Operations Runbook

## PR Description
This PR performs a full audit of all documentation produced across Phases 1–30, correcting drift found between documentation and the final codebase (logged in `docs/documentation-audit-log.md`), publishes a verified OpenAPI reference synced against the live running app, adds plain-language end-user guides and a consolidated on-call runbook, and polishes the root `README.md`/`CONTRIBUTING.md`. No application behavior is changed; only docstrings are added/corrected in source files. Reviewers should spot-check the audit log against a few original phase docs to confirm drift was genuinely caught and fixed.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```

```markdown
# PHASE 32 — Final Refactoring

## Act as
a Senior Staff Software Engineer and Technical Lead performing a final pre-release code-quality and architecture-conformance pass across the entire codebase.

## Objective
Perform a comprehensive final refactoring pass across the entire platform (Phases 1–31): eliminate any accumulated technical debt, dead code, architecture-layering violations, duplicated logic, and inconsistencies, without changing external behavior, backed by the full existing test suite as a safety net.

## Business Requirements
- The codebase must be release-ready: internally consistent, free of dead/duplicated code, and fully conformant with the Phase 3 architecture rules, so it can be confidently maintained and extended long-term.

## Technical Requirements
- Run the Phase 4 `import-linter`/dependency-cruiser contracts across the final codebase and fix any violation found (any `domain`/`application` module that crept in a forbidden `infrastructure` import over the course of Phases 5–30).
- Run static dead-code detection (`vulture` for Python, `ts-prune`/ESLint `no-unused-vars` for TypeScript) and remove genuinely unused code, double-checking each candidate isn't dynamically referenced (e.g., a Celery task registered by string name, a Pydantic model used only via `model_validate` reflection) before removal.
- Run duplication detection (`jscpd` or similar, applicable to both Python and TypeScript) and extract genuinely duplicated logic into shared utilities/base classes where doing so doesn't violate the Phase 3 layering (e.g., duplicated validation logic across two application services extracted into a shared `domain` value-object method, not a cross-cutting infrastructure helper misplaced in the wrong layer).
- Re-run the full test suite (unit, integration, E2E from Phases 21–23) after every refactor to guarantee no behavior change; any refactor that breaks a test is either corrected or reverted, never accompanied by weakening/deleting the test to make it pass.
- Perform a final consistency pass on naming conventions, error-code usage (Phase 19), logging patterns (Phase 18), and configuration usage (Phase 20) across all modules, correcting any inconsistency found (e.g., two similar services that ended up using slightly different exception-raising patterns).
- Update `CHANGELOG.md` with a consolidated summary of the full v1.0.0 release scope, referencing every phase.
- Tag the release candidate (`git tag v1.0.0-rc1`, documented instructions) once all of the above passes cleanly.

## Architecture Rules
- Zero tolerance for any remaining Phase 3 layering violation — this phase's dependency-direction check must pass with zero exceptions/waivers.
- Any extracted shared utility must be placed in the architecturally-correct layer (`domain` for pure business rules with no I/O, `application` for cross-service use-case composition, a shared `infrastructure` module only for genuinely infrastructural cross-cutting concerns) — never a grab-bag `utils.py` that mixes layers.

## Coding Rules
- Full type hints/mypy-strict and ESLint/Prettier clean across the entire codebase, not just newly-touched files (run the full linters over the whole tree as part of this phase's verification).
- No refactor introduces new external behavior/features — this phase is strictly internal-quality improvement (verified by the unchanged test-suite outcomes, aside from tests explicitly updated to reflect a corrected internal structure without changed observable behavior).

## Folder Scope
- Entire `backend/` and `frontend/` source trees (refactoring scope), plus `CHANGELOG.md` and `docs/documentation-audit-log.md` updates reflecting this phase's changes.

## Files Allowed to Modify
- Any source file, strictly for refactoring purposes (dead-code removal, duplication extraction, layering-violation fixes, naming/consistency corrections) — every such change enumerated in the PR description with its specific justification (which tool/check flagged it).

## Files Forbidden to Modify
- Nothing is categorically forbidden in this phase given its whole-codebase scope, but every single change must be traceable to a specific, named finding from the audits described above — no unexplained/unjustified edits.

## Implementation Details
- Produce `docs/refactoring/final-audit-log.md` enumerating every finding from each tool (import-linter, vulture/ts-prune, jscpd, manual naming/consistency review) and the corresponding fix (or explicit "false positive, no action" justification for anything not acted on).
- Refactors are committed in small, reviewable, logically-grouped commits (e.g., one commit per tool's findings) rather than one giant undifferentiated diff, to keep the PR reviewable despite its broad scope.

## Edge Cases
- A piece of "dead code" that's actually a documented public extension point for future use (e.g., an interface method required by `Protocol` conformance but not yet called anywhere) is correctly identified as intentional and left in place, with a comment/doc note explaining why, rather than removed.
- A refactor that would improve internal structure but risks destabilizing a fragile area right before release is explicitly deferred and logged as a follow-up ticket rather than rushed in — judgment call documented with reasoning.

## Security Requirements
- Re-run the Phase 29 security-scan suite (dependency/SAST/secrets) after this phase's refactor to confirm no regression was introduced by the restructuring.

## Performance Requirements
- Re-run the Phase 30 load tests after this phase's refactor to confirm no performance regression was introduced (the whole point of "no behavior change" includes no performance-characteristic change beyond incidental, clearly-neutral-or-positive effects).

## Testing
- Full test suite (unit, integration, E2E) passes at 100% with no test weakened/removed to accommodate a refactor — any test change is a strict like-for-like adaptation to a corrected internal structure, documented individually.
- Coverage thresholds (Phase 21) still met or improved after refactoring.

## Documentation
- `docs/refactoring/final-audit-log.md` as specified, `CHANGELOG.md` v1.0.0 consolidated entry, final update to `docs/documentation-audit-log.md` (Phase 31) if this phase's changes affect any documented behavior/structure references.

## Definition of Done
- Zero architecture-layering violations remain.
- Dead code and duplication findings are each resolved or explicitly, individually justified as intentional.
- Full test suite green with unchanged/improved coverage; security-scan and load-test re-runs show no regression.
- `v1.0.0-rc1` tagged.

## Git Commit
refactor(release): eliminate dead code, duplication, and layering violations; finalize v1.0.0 release candidate

## Branch Name
refactor/phase-32-final-refactoring

## PR Title
Phase 32: Final Refactoring — Whole-Codebase Cleanup and v1.0.0 Release Candidate

## PR Description
This PR performs the final pre-release refactoring pass across the entire codebase: zero remaining Clean Architecture layering violations, resolved dead-code and duplication findings (each individually justified in `docs/refactoring/final-audit-log.md`), and a full naming/error-handling/logging/configuration consistency pass — all verified to introduce no behavior, security, or performance regressions via re-run of the full test suite, Phase 29 security scans, and Phase 30 load tests. `v1.0.0-rc1` is tagged upon merge. Reviewers should confirm every changed line traces to a specific, named audit finding in the log, and that no test was weakened to accommodate a refactor.

After completing this phase:
1. Explain everything implemented.
2. Explain design decisions.
3. List modified files.
4. Generate git commands.
5. Generate Conventional Commit.
6. Generate CHANGELOG entry.
7. Wait for confirmation before continuing.
```