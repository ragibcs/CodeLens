# Functional Requirements Specification

## 1. Document Overview
This document defines the functional requirements (FRs) for the **AI Code Review Platform**. Every functional requirement is assigned a unique, immutable identifier (`FR-XXX`), grouped by functional domain, and mapped to specific implementation phases in the 32-phase master plan.

---

## 2. Requirement Structure & Metadata Standard
Each functional requirement adheres to the following specification standard:

- **ID**: Greppable unique requirement identifier (`FR-001` through `FR-022`).
- **Domain**: High-level functional area.
- **Title**: Imperative summary of the requirement.
- **Description**: Detailed behavior, inputs, business logic, outputs, and edge-case handling.
- **Acceptance Criteria**: Verifiable statements of success.
- **Definition of Ready (DoR)**: Checklist required before QA/Test derivation in downstream phases.
- **Traceability Phase Mapping**: Phase(s) within the 32-phase plan responsible for implementation.

---

## 3. Domain 1: Authentication & Multi-Tenancy (Auth)

### FR-001: Multi-Tenant Organization Hierarchy
- **Domain**: Auth
- **Description**: The platform MUST enforce a strict 4-tier hierarchical multi-tenant model: `Organization -> Team -> Repository -> User`. Every API request and database query MUST be scoped to an `organization_id` to guarantee absolute data isolation.
- **Acceptance Criteria**:
  1. A user belonging to Organization A cannot view, query, or mutate repositories, scans, or findings belonging to Organization B under any condition.
  2. Teams exist exclusively within a parent Organization.
  3. Repositories are mapped to Teams or directly to an Organization.
- **Definition of Ready**: Tenant isolation test scenarios defined; schema model for organization scoping specified.
- **Traceability**: Phase 7 (Database & Data Layer), Phase 8 (Auth & Multi-Tenancy)

### FR-002: GitHub OAuth SSO & Authentication
- **Domain**: Auth
- **Description**: The platform MUST authenticate users exclusively via GitHub OAuth 2.0. Upon success, the system MUST issue a secure, short-lived JWT access token (15-minute expiration) and a cryptographically secured refresh token (7-day expiration).
- **Acceptance Criteria**:
  1. Login page provides "Sign in with GitHub" OAuth redirect.
  2. User profile attributes (GitHub user ID, username, email, avatar URL) are synchronized upon authentication.
  3. Expired access tokens return HTTP 401 Unauthorized with a structured token refresh payload challenge.
- **Definition of Ready**: GitHub OAuth App credentials flow documented; JWT token signing and verification logic defined.
- **Traceability**: Phase 8 (Auth & Multi-Tenancy), Phase 24 (Frontend Auth UI)

### FR-003: Session Management & Token Revocation
- **Domain**: Auth
- **Description**: The system MUST store active sessions in Redis and support immediate token revocation upon user logout or security invalidation events.
- **Acceptance Criteria**:
  1. Calling `POST /api/v1/auth/logout` invalidates the active refresh token in Redis immediately.
  2. Subsequent API requests using a revoked token are rejected with HTTP 401.
- **Definition of Ready**: Redis session schema and TTL revocation strategy documented.
- **Traceability**: Phase 8 (Auth & Multi-Tenancy)

---

## 4. Domain 2: GitHub Integration (GitHub Integration)

### FR-004: GitHub App Installation & Authorization
- **Domain**: GitHub Integration
- **Description**: The platform MUST integrate via a dedicated GitHub App to request minimal required permission scopes (`pull_requests:read/write`, `contents:read`, `checks:write`, `statuses:read/write`, `metadata:read`).
- **Acceptance Criteria**:
  1. Admins can install the GitHub App onto an organization or selected repositories.
  2. Installation ID and access tokens are securely bound to the tenant's Organization record.
  3. Webhook subscription events (`pull_request`, `push`, `installation`) are registered upon installation.
- **Definition of Ready**: GitHub App manifest and permission scopes documented.
- **Traceability**: Phase 10 (GitHub Integration), Phase 11 (Repository Management)

### FR-005: Inbound GitHub Webhook Processing & Signature Verification
- **Domain**: GitHub Integration
- **Description**: The system MUST expose a public endpoint (`POST /api/v1/webhooks/github`) to receive real-time webhook events. Every incoming request MUST be verified using HMAC-SHA256 signature against the configured `GITHUB_WEBHOOK_SECRET` before processing.
- **Acceptance Criteria**:
  1. Invalid HMAC signatures return HTTP 401 immediately without queuing or payload parsing.
  2. Valid events (`pull_request.opened`, `pull_request.synchronize`, `push`) are parsed and pushed onto the Redis event processing queue.
  3. Webhook delivery idempotency is enforced via `X-GitHub-Delivery` header verification. Duplicate webhooks return HTTP 200 with an idempotent acknowledgement.
- **Definition of Ready**: HMAC verification middleware design specified; webhook event payload structure mapped.
- **Traceability**: Phase 10 (GitHub Integration), Phase 15 (Review Job Orchestration)

### FR-006: GitHub Checks API & Status Synchronization
- **Domain**: GitHub Integration
- **Description**: The platform MUST publish scan progress and review summaries back to GitHub via the GitHub Checks API and Statuses API.
- **Acceptance Criteria**:
  1. Creating a review job posts a `queued` or `in_progress` Check Run to the corresponding GitHub PR commit.
  2. Scan completion updates the Check Run to `success` or `failure`, including a markdown summary of static analysis findings and AI code review suggestions.
- **Definition of Ready**: GitHub Checks API payload mapping defined.
- **Traceability**: Phase 10 (GitHub Integration), Phase 18 (Notification System)

---

## 5. Domain 3: Repository & Scanning Engine (Scanning)

### FR-007: Repository Synchronization & Discovery
- **Domain**: Scanning
- **Description**: The platform MUST allow Organization Admins to synchronize accessible GitHub repositories, storing metadata (name, full_name, default_branch, private/public status, language distribution).
- **Acceptance Criteria**:
  1. Triggering repository sync fetches all repositories available to the tenant's GitHub App installation.
  2. Discovered repositories are persisted in PostgreSQL under the tenant's organization hierarchy.
- **Definition of Ready**: Repository domain entity and sync endpoint specification complete.
- **Traceability**: Phase 11 (Repository Management), Phase 25 (Frontend Repo UI)

### FR-008: Repository Size Classification & Quota Enforcement
- **Domain**: Scanning
- **Description**: Upon scan initialization, the scanning engine MUST analyze repository metrics (Lines of Code [LOC], file count, repository size) and classify the repository into Size Tiers: Small (<10k LOC), Medium (10k-100k LOC), Large (100k-500k LOC), Monorepo (>500k LOC).
- **Acceptance Criteria**:
  1. Classification dictates maximum concurrent job limits and processing SLA targets.
  2. Large and Monorepo tiers trigger file exclusion filters (`.reviewignore`, vendor directories, generated code) automatically.
- **Definition of Ready**: SLA targets and file-filtering rules specified per size tier.
- **Traceability**: Phase 11 (Repository Management), Phase 12 (Scanning Engine)

### FR-009: Incremental PR Diff Extraction
- **Domain**: Scanning
- **Description**: For PR-triggered reviews, the scanning engine MUST extract only modified, added, or deleted files and unified git diffs between base and head commits.
- **Acceptance Criteria**:
  1. Only modified lines and surrounding context (±10 lines) are passed to static analysis and AI review engines.
  2. Files matching binary signatures, vendor locks (e.g. `package-lock.json`), or `.reviewignore` patterns are ignored.
- **Definition of Ready**: Git diff parsing algorithm and context extraction specs complete.
- **Traceability**: Phase 12 (Scanning Engine)

### FR-010: Full Repository Shallow Scanning
- **Domain**: Scanning
- **Description**: For full-repository scans (scheduled or manual trigger), the engine MUST perform a shallow git clone (`--depth 1`) of the target branch, analyzing source files across supported programming languages.
- **Acceptance Criteria**:
  1. Clone operation uses transient, sandboxed directories cleaned immediately after scan completion.
  2. If clone fails (e.g., restricted permission, invalid branch), job transitions to `failed` status with a descriptive error code.
- **Definition of Ready**: Sandboxed clone manager and cleanup handler design verified.
- **Traceability**: Phase 12 (Scanning Engine)

---

## 6. Domain 4: Static Analysis Engine (Static Analysis)

### FR-011: Multi-Linter Execution Orchestration
- **Domain**: Static Analysis
- **Description**: The static analysis engine MUST orchestrate deterministic, static-analysis tools (Ruff, Bandit, Semgrep, ESLint) matching the repository's detected languages.
- **Acceptance Criteria**:
  1. Python repos execute Ruff and Bandit; JS/TS repos execute ESLint; polyglot repos execute Semgrep rulesets.
  2. Tools run concurrently in isolated execution contexts with strict execution timeouts (maximum 3 minutes per tool).
- **Definition of Ready**: Linter tool runner interface and timeout wrappers documented.
- **Traceability**: Phase 13 (Static Analysis Engine)

### FR-012: Finding Canonicalization & Severity Mapping
- **Domain**: Static Analysis
- **Description**: Output from disparate static analysis tools MUST be normalized into a unified platform `Finding` schema containing: rule ID, category (Security, Bug, Code Style, Performance), severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`), file path, line start, line end, and tool source.
- **Acceptance Criteria**:
  1. Tool-specific severities are normalized against canonical platform severity levels.
  2. Every finding is pinned to exact line numbers and commit SHA.
- **Definition of Ready**: Canonical `Finding` schema and normalization table established.
- **Traceability**: Phase 13 (Static Analysis Engine), Phase 16 (Finding Aggregation)

### FR-013: Graceful Degraded Language Handling
- **Domain**: Static Analysis
- **Description**: Repositories containing unsupported or unconfigured languages MUST degrade gracefully to "Unsupported Language" state for static analysis without failing the overall review job or AI review phase.
- **Acceptance Criteria**:
  1. Unsupported files generate an informational scan summary log entry.
  2. The review job continues execution to completion.
- **Definition of Ready**: Language detection fallback rules specified.
- **Traceability**: Phase 13 (Static Analysis Engine)

---

## 7. Domain 5: AI Review Engine (AI Review)

### FR-014: Pluggable AI Provider Abstraction
- **Domain**: AI Review
- **Description**: The AI review engine MUST interface with AI models via a pluggable provider interface (`AIProviderPort`). The primary provider MUST use the Anthropic Claude API (via the official Python SDK), with structural abstraction allowing additional providers (e.g. OpenAI, custom local models) without modifying application code.
- **Acceptance Criteria**:
  1. Switching default AI provider or model version requires zero code changes (config/environment driven).
  2. Interface enforces strict input token budgeting, prompt construction, structured JSON output validation, and fallback handling.
- **Definition of Ready**: `AIProviderPort` interface contract and Pydantic response models defined.
- **Traceability**: Phase 3 (Software Architecture), Phase 14 (AI Review Engine)

### FR-015: Context-Aware Prompt Construction
- **Domain**: AI Review
- **Description**: Prompts sent to the AI engine MUST combine the code diff/files, static analysis findings, project metadata, and organization review rules to maximize reasoning quality while minimizing token usage.
- **Acceptance Criteria**:
  1. Static analysis findings are embedded directly in the prompt context so the AI model can validate, refine, or explain static issues.
  2. Code diffs exceeding context window limits are chunked intelligently by file/module boundary.
- **Definition of Ready**: Prompt template structure and chunking algorithm specified.
- **Traceability**: Phase 14 (AI Review Engine)

### FR-016: Structured AI Finding Generation & Validation
- **Domain**: AI Review
- **Description**: The AI model MUST return code review suggestions adhering to a strict Pydantic JSON schema containing: category, severity, title, explanation, suggested code replacement (diff format), confidence score (0.0 to 1.0), file path, and line numbers.
- **Acceptance Criteria**:
  1. Responses failing schema validation are automatically retried up to 2 times with explicit schema error feedback.
  2. Unresolvable AI outputs are discarded safely, and a degraded partial review is returned rather than failing the job.
  3. Every AI finding MUST map to an existing file and line number in the source diff; hallucinated or non-existent file/line references MUST be rejected.
- **Definition of Ready**: Output JSON schema and validation middleware specified.
- **Traceability**: Phase 14 (AI Review Engine), Phase 16 (Finding Aggregation)

---

## 8. Domain 6: Reporting & Aggregation (Reporting)

### FR-017: Finding Deduplication & Aggregation
- **Domain**: Reporting
- **Description**: The platform MUST aggregate findings from static analysis and AI review, deduplicating overlapping findings on identical file/line coordinates.
- **Acceptance Criteria**:
  1. When static analysis and AI review identify the same line/issue, the finding is merged, elevating AI confidence score and referencing both sources.
  2. Aggregated findings are stored in PostgreSQL with parent `ReviewJob` reference.
- **Definition of Ready**: Deduplication key matching algorithm specified.
- **Traceability**: Phase 16 (Finding & Report Aggregation)

### FR-018: Multi-Format Review Report Generation
- **Domain**: Reporting
- **Description**: Review jobs MUST produce both human-readable Markdown reports (for GitHub comments / web UI) and machine-readable JSON reports (for API consumers and security compliance pipelines).
- **Acceptance Criteria**:
  1. Markdown report includes executive summary, severity breakdown table, and inline code suggestion blocks.
  2. JSON report adheres to standardized schema published at `/api/v1/schemas/review-report.json`.
- **Definition of Ready**: Markdown report template and JSON schema published.
- **Traceability**: Phase 16 (Finding & Report Aggregation), Phase 26 (Frontend Review Report UI)

---

## 9. Domain 7: Dashboard & Analytics (Dashboard)

### FR-019: Code Quality & Security Trend Metrics API
- **Domain**: Dashboard
- **Description**: The platform MUST expose aggregated analytical endpoints (`GET /api/v1/analytics/trends`, `GET /api/v1/analytics/findings-summary`) calculated strictly from real database scan records.
- **Acceptance Criteria**:
  1. Analytics endpoint calculates: total scans, mean review time, open security findings by severity, and quality score trends over time (7d, 30d, 90d).
  2. If zero scan data exists for a tenant, API returns HTTP 200 with an empty data envelope (`{"metrics": [], "message": "No data available"}`); hardcoded or mock metrics are strictly forbidden.
- **Definition of Ready**: Analytics query definitions and empty state response schemas defined.
- **Traceability**: Phase 17 (Dashboard API), Phase 27 (Frontend Dashboard UI)

### FR-020: Reviewer vs. AI Agreement Metrics
- **Domain**: Dashboard
- **Description**: The system MUST track developer interaction with AI suggestions (accepted, rejected, marked false positive) to compute agreement and accuracy metrics.
- **Acceptance Criteria**:
  1. Developers can mark an AI suggestion as Accepted, Rejected, or False Positive via UI or GitHub PR comment reaction.
  2. Agreement metrics dashboard shows percentage of accepted vs. rejected AI findings per team and ruleset.
- **Definition of Ready**: Suggestion feedback tracking schema and agreement formula defined.
- **Traceability**: Phase 17 (Dashboard API), Phase 27 (Frontend Dashboard UI)

---

## 10. Domain 8: Notifications (Notifications)

### FR-021: Multi-Channel Event Notifications
- **Domain**: Notifications
- **Description**: The system MUST support configurable event notifications for critical findings, scan completions, and job failures across multiple delivery channels: GitHub PR Comments, Slack Webhooks, and Email.
- **Acceptance Criteria**:
  1. Users/Admins configure notification preferences per team/repository.
  2. Critical severity security findings trigger immediate high-priority alerts to configured Slack channels.
  3. Notification delivery status and failure retries are tracked in background task queues.
- **Definition of Ready**: Notification dispatcher contract and template specs complete.
- **Traceability**: Phase 18 (Notification System)

---

## 11. Domain 9: Administration & Role-Based Access Control (Admin)

### FR-022: Role-Based Access Control Enforcement (RBAC)
- **Domain**: Admin
- **Description**: The platform MUST enforce role-based permissions across four discrete roles: `Admin`, `Reviewer`, `Developer`, `Viewer`.
- **Acceptance Criteria**:
  1. `Admin`: Full organization management, GitHub App configuration, member invite/role assignment, notification setup, audit log viewing.
  2. `Reviewer`: Can trigger scans, adjust repository rulesets, accept/reject findings, re-run reviews.
  3. `Developer`: Can view reports, trigger PR reviews, provide feedback on AI suggestions.
  4. `Viewer`: Read-only access to dashboards, reports, and summary metrics.
  5. Requests attempting unauthorized actions MUST return HTTP 403 Forbidden with clear error message.
- **Definition of Ready**: RBAC permission matrix defined across all API endpoints.
- **Traceability**: Phase 9 (Role-Based Access Control), Phase 24 (Frontend Auth & Org UI)

---

## 12. Summary Table of Functional Requirements (FR-001 to FR-022)

| Requirement ID | Domain | Short Title | Implementing Phase(s) |
|---|---|---|---|
| FR-001 | Auth | Multi-Tenant Organization Hierarchy | Phase 7, Phase 8 |
| FR-002 | Auth | GitHub OAuth SSO & Authentication | Phase 8, Phase 24 |
| FR-003 | Auth | Session Management & Token Revocation | Phase 8 |
| FR-004 | GitHub Integration | GitHub App Installation & Authorization | Phase 10, Phase 11 |
| FR-005 | GitHub Integration | Inbound Webhook Processing & HMAC | Phase 10, Phase 15 |
| FR-006 | GitHub Integration | GitHub Checks API & Status Synchronization | Phase 10, Phase 18 |
| FR-007 | Scanning | Repository Synchronization & Discovery | Phase 11, Phase 25 |
| FR-008 | Scanning | Size Classification & Quota Enforcement | Phase 11, Phase 12 |
| FR-009 | Scanning | Incremental PR Diff Extraction | Phase 12 |
| FR-010 | Scanning | Full Repository Shallow Scanning | Phase 12 |
| FR-011 | Static Analysis | Multi-Linter Execution Orchestration | Phase 13 |
| FR-012 | Static Analysis | Finding Canonicalization & Severity Mapping | Phase 13, Phase 16 |
| FR-013 | Static Analysis | Graceful Degraded Language Handling | Phase 13 |
| FR-014 | AI Review | Pluggable AI Provider Abstraction | Phase 3, Phase 14 |
| FR-015 | AI Review | Context-Aware Prompt Construction | Phase 14 |
| FR-016 | AI Review | Structured AI Finding Validation | Phase 14, Phase 16 |
| FR-017 | Reporting | Finding Deduplication & Aggregation | Phase 16 |
| FR-018 | Reporting | Multi-Format Review Report Generation | Phase 16, Phase 26 |
| FR-019 | Dashboard | Code Quality & Security Trend Metrics API | Phase 17, Phase 27 |
| FR-020 | Dashboard | Reviewer vs. AI Agreement Metrics | Phase 17, Phase 27 |
| FR-021 | Notifications | Multi-Channel Event Notifications | Phase 18 |
| FR-022 | Admin | Role-Based Access Control Enforcement | Phase 9, Phase 24 |
