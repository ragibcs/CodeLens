# System Design Specification: AI Code Review Platform

## 1. Executive Summary & Architectural Principles

This document defines the system-level design for the **AI Code Review Platform**. It translates the business and functional requirements (`FR-001` through `FR-022`) and non-functional specifications (`NFR-001` through `NFR-014`) established in Phase 1 into a concrete, distributed, event-driven system architecture.

### Key Design Principles:
1. **Event-Driven Asynchronous Pipeline**: All long-running scan operations (git cloning, static analysis execution, AI model inference, report generation) are completely decoupled from synchronous HTTP request loops via Redis-backed Celery job queues (`NFR-002`, `NFR-004`).
2. **Hexagonal Architecture (Ports & Adapters)**: Every external integration (GitHub REST/GraphQL API, Anthropic Claude API, Slack Webhooks, S3 Object Storage) is isolated behind explicit interface ports defined in the domain layer (`FR-014`, `NFR-001`).
3. **Strict Data Isolation**: Multi-tenant database isolation is enforced across every query path by binding all entity models and queries to an `organization_id` (`FR-001`, `NFR-007`).
4. **Resilience & Graceful Degradation**: Outbound provider failures (e.g., Anthropic rate limits, linter timeouts) trigger exponential backoff, circuit breaking, and partial report generation rather than total scan failure (`FR-013`, `NFR-012`).

---

## 2. Component Design & Responsibility Matrix

The system consists of 9 core logical components:

```
                  +-------------------------------------------------+
                  |             GitHub Webhook Receiver             |
                  +------------------------+------------------------+
                                           | (HMAC Verified)
                                           v
                  +-------------------------------------------------+
                  |           Redis Event Queue & Cache             |
                  +------------------------+------------------------+
                                           | (Job Dispatch)
                                           v
+-----------------+   +-------------------------------------------------+   +------------------+
|   API Gateway   |   |           Celery Worker Orchestrator            |   | Static Analysis  |
|    (FastAPI)    |<->|                                                 |<->|     Runners      |
+-----------------+   +--------------------+-------+--------------------+   +------------------+
         |                                 |       |
         v                                 v       v
+-----------------+               +-----------------+   +-------------------+
|   PostgreSQL    |               | AI Review Engine|   | Notification Svc  |
| (System Record) |               | (Claude Adapter)|   | (Slack / GitHub)  |
+-----------------+               +-----------------+   +-------------------+
```

### 2.1 API Gateway / Backend Service (FastAPI)
- **Responsibilities**: Serves RESTful API endpoints for user authentication, repository management, dashboard analytics, user RBAC, and ruleset configurations (`FR-002`, `FR-007`, `FR-019`, `FR-022`).
- **Inputs**: HTTP requests from Web UI / API clients with JWT Bearer tokens.
- **Outputs**: Standardized JSON responses conforming to OpenAPI specs; HTTP error envelopes on failure.
- **Failure Modes**: Invalid JWTs return HTTP 401; unauthorized role actions return HTTP 403; database connection timeouts trigger HTTP 503 degrades.
- **Traceability**: `FR-001`, `FR-002`, `FR-003`, `FR-019`, `FR-022`, `NFR-002`, `NFR-013`

### 2.2 GitHub Webhook Receiver
- **Responsibilities**: Ingests incoming GitHub webhook payloads (`pull_request`, `push`, `installation`), validates cryptographic HMAC signatures, enforces idempotency, and enqueues event tasks (`FR-005`).
- **Inputs**: Raw POST requests from GitHub Webhook service containing `X-Hub-Signature-256` and `X-GitHub-Delivery` headers.
- **Outputs**: HTTP 200/202 acknowledgements; enqueued Redis job events.
- **Failure Modes**: Signature mismatches return HTTP 401 immediately without enqueuing; Redis cluster disconnect triggers HTTP 500 retry signals to GitHub.
- **Traceability**: `FR-005`, `NFR-004`, `NFR-005`

### 2.3 Async Job Orchestrator & Worker Pool (Celery + Redis)
- **Responsibilities**: Drives the asynchronous state machine for review jobs (`queued -> cloning -> static_analysis -> ai_review -> aggregating -> report_ready -> notified -> completed | failed`), managing task scheduling, concurrency limits, and retry queues (`FR-008`, `FR-015`).
- **Inputs**: Redis job events containing `job_id`, `repository_id`, `commit_sha`, and `pull_request_number`.
- **Outputs**: State machine database transitions, worker execution contexts.
- **Failure Modes**: Task timeouts move jobs to `failed` state with detailed error logs; worker crashes trigger automatic task re-delivery up to 3 retry attempts.
- **Traceability**: `FR-008`, `FR-010`, `FR-015`, `NFR-003`, `NFR-009`, `NFR-010`

### 2.4 Static Analysis Runner Service
- **Responsibilities**: Executes language-specific static analysis tools (Ruff, Bandit, Semgrep, ESLint) concurrently inside sandboxed ephemeral containers or sub-processes (`FR-011`, `FR-013`).
- **Inputs**: Cloned source code workspace directory path, repository language manifest, ruleset config.
- **Outputs**: Raw tool execution logs, un-normalized static analysis findings JSON.
- **Failure Modes**: Linter process crash or timeout (3 min cap) logs warnings and yields partial results without breaking the job pipeline.
- **Traceability**: `FR-011`, `FR-012`, `FR-013`, `NFR-003`

### 2.5 AI Review Engine (`AIProviderPort` & Claude Adapter)
- **Responsibilities**: Constructs context-rich prompts incorporating code diffs, static analysis findings, and rulesets; invokes the Anthropic Claude API; validates output against Pydantic schemas (`FR-014`, `FR-015`, `FR-016`).
- **Inputs**: Git unified diff context, normalized static analysis findings, team rule prompt templates.
- **Outputs**: Structured JSON array of AI findings with inline file/line coordinates, severity, confidence scores, and code replacement suggestions.
- **Failure Modes**: Schema validation failures trigger up to 2 retry attempts with error feedback; API rate limits (429) activate exponential backoff and circuit breaking (`NFR-012`).
- **Traceability**: `FR-014`, `FR-015`, `FR-016`, `NFR-008`, `NFR-012`

### 2.6 Finding Aggregator & Deduplicator
- **Responsibilities**: Normalizes findings from static analysis linters and AI reviews into canonical `Finding` entities; deduplicates overlapping findings on identical file/line numbers (`FR-012`, `FR-017`).
- **Inputs**: Static analysis findings list, AI findings list.
- **Outputs**: Deduplicated, prioritized list of canonical `Finding` records stored in PostgreSQL.
- **Failure Modes**: Schema normalization errors fall back to raw issue persistence with `LOW` severity flags.
- **Traceability**: `FR-012`, `FR-017`

### 2.7 Report Generator Service
- **Responsibilities**: Compiles aggregated findings into human-readable Markdown reports (for PR inline comments and UI rendering) and machine-readable JSON compliance reports (`FR-018`).
- **Inputs**: Aggregated `Finding` entities, `ReviewJob` metadata.
- **Outputs**: Formatted Markdown string, validated JSON schema payload, S3 object storage upload.
- **Failure Modes**: Formatting errors trigger fallback to basic plaintext finding summaries.
- **Traceability**: `FR-018`, `FR-026`

### 2.8 Notification Service
- **Responsibilities**: Dispatches review summaries and real-time security alerts to external channels: GitHub PR Check Runs/comments, Slack webhooks, and email (`FR-006`, `FR-021`).
- **Inputs**: Completed `ReviewReport` metadata, organization notification routing rules.
- **Outputs**: Outbound HTTP requests to GitHub API, Slack Webhook API, SMTP server.
- **Failure Modes**: External notification endpoint failures are retried via Celery notification queue without affecting job completion status.
- **Traceability**: `FR-006`, `FR-021`

### 2.9 Persistence Layer (PostgreSQL, Redis, Object Storage)
- **Responsibilities**:
  - **PostgreSQL 16**: System of record for tenants, users, repositories, review jobs, findings, audit logs (`FR-001`, `NFR-007`, `NFR-014`).
  - **Redis 7**: Distributed task queue, rate limiting counters, session store (`FR-003`, `NFR-004`).
  - **MinIO / AWS S3**: Object storage for large raw git diffs, full scan artifact archives, and exported audit reports (`NFR-003`).
- **Inputs**: Structured SQL queries, Redis commands, binary object blobs.
- **Outputs**: Persisted state records, cached tokens, presigned S3 URLs.
- **Failure Modes**: Database read-replica failover; Redis AOF persistence recovery.
- **Traceability**: `FR-001`, `FR-003`, `NFR-005`, `NFR-007`, `NFR-014`

---

## 3. Data Flow & Integration Sequences

The system supports three primary data flows:

### 3.1 PR Review Flow (Incremental Scan)
1. **GitHub PR Event**: Developer opens/updates a PR. GitHub posts a webhook to `/api/v1/webhooks/github`.
2. **Ingestion & Validation**: Webhook Receiver verifies HMAC signature (`NFR-005`). Receiver checks Redis for `X-GitHub-Delivery` header to ensure idempotency (`FR-005`).
3. **Check Run Creation**: Webhook receiver creates a `ReviewJob` record (`queued`) in DB and posts a `queued` Check Run to GitHub via Checks API (`FR-006`).
4. **Worker Dispatch**: Celery worker picks up job from Redis queue, transitions job state to `cloning`.
5. **Diff Extraction**: Worker fetches incremental unified PR diff via GitHub API adapter (`FR-009`).
6. **Parallel Linter Execution**: Static Analysis Runner runs linters (Ruff, ESLint, Bandit) concurrently on modified files (`FR-011`). State updates to `static_analysis`.
7. **AI Reasoning Pass**: AI Review Orchestrator constructs context prompt (diff + linter findings + ruleset) and calls Anthropic API via `AIProviderPort` (`FR-014`, `FR-015`). State updates to `ai_review`.
8. **Deduplication & Report Assembly**: Finding Aggregator merges matching findings (`FR-017`). Report Generator builds Markdown report and JSON payload (`FR-018`). State updates to `aggregating` -> `report_ready`.
9. **Notification & GitHub Posting**: Notification Service posts inline review comments to GitHub PR lines and updates Check Run to `success` (`FR-006`, `FR-021`). State transitions to `completed`.

### 3.2 Full Repository Scan Flow
1. **Trigger**: User initiates full scan via Web UI (`POST /api/v1/repositories/{id}/scans`) or scheduled cron job.
2. **Classification**: System verifies tenant quota (`NFR-009`) and classifies repo size tier (`FR-008`).
3. **Sandboxed Clone**: Celery worker performs shallow git clone (`--depth 1`) in a transient sandboxed directory (`FR-010`).
4. **Full SAST Sweep**: Static Analysis Runner executes Semgrep and language-specific linters across whole tree (`FR-011`).
5. **Chunked AI Analysis**: Code tree is chunked into logical modules; AI Review Orchestrator runs parallel review passes (`FR-015`).
6. **Persistence & Sandbox Cleanup**: Findings are saved to PostgreSQL; transient git workspace directory is forcefully purged (`FR-010`).
7. **Dashboard Update**: Dashboard analytics cache is invalidated and updated (`FR-019`).

### 3.3 Notification Flow
1. **Event Trigger**: Finding Aggregator detects a `CRITICAL` or `HIGH` severity security vulnerability.
2. **Routing Lookup**: Notification Service queries team notification rules in DB (`FR-021`).
3. **Multi-Channel Dispatch**: Service concurrently fires Slack webhook payload to target channel and enqueues email alert task (`FR-021`).

---

## 4. Review Job State Machine

Review jobs move through a deterministic 9-state lifecycle:

```
[queued] -> [cloning] -> [static_analysis] -> [ai_review] -> [aggregating] -> [report_ready] -> [notified] -> [completed]
   |            |                |                 |               |               |             |
   +------------+----------------+-----------------+---------------+---------------+-------------+----> [failed]
```

### State Machine Transition Rules:
- `queued`: Initial state upon webhook receipt or manual trigger.
- `cloning`: Git diff extracted or shallow clone initiated.
- `static_analysis`: Linters (Ruff, Bandit, ESLint, Semgrep) executing concurrently.
- `ai_review`: Prompts sent to Anthropic Claude API via `AIProviderPort`.
- `aggregating`: Static analysis findings and AI findings undergoing deduplication.
- `report_ready`: Markdown and JSON reports compiled and stored in S3/PostgreSQL.
- `notified`: Notifications dispatched to GitHub Checks API, PR comments, and Slack.
- `completed`: Final successful terminal state.
- `failed`: Terminal error state reached if an unrecoverable crash or SLA timeout occurs.

---

## 5. Edge Cases & Resilience Engineering

### 5.1 Webhook Delivery Duplication & Idempotency
- **Mechanism**: GitHub webhooks include a unique UUID in `X-GitHub-Delivery`. The Webhook Receiver executes an atomic Redis `SETNX webhook_id {job_id} EX 86400` check before processing.
- **Outcome**: Duplicate webhook deliveries return HTTP 200 with `{"status": "duplicate_ignored"}` within <5ms, preventing duplicate job execution (`FR-005`, `NFR-004`).

### 5.2 Partial Job Failure Recovery
- **Scenario**: Static analysis completes successfully, but Anthropic API fails after retries due to an extended vendor outage.
- **Mechanism**: The orchestrator intercepts the AI phase error, logs an error event, and marks `ai_review_status = "degraded_failed"`. The job continues to `aggregating` using static analysis findings alone.
- **Outcome**: The PR check run completes with status `success_degraded` and posts static analysis findings, appending a notice: *"AI Review temporarily unavailable; static analysis results complete."* (`FR-013`, `NFR-012`).

### 5.3 Worker Saturation & Backpressure Control
- **Mechanism**: Celery queue depths are monitored continuously in Redis. If queue depth exceeds 50 pending jobs:
  1. Low-priority scheduled full repo scans are paused automatically.
  2. High-priority PR review webhooks continue to queue up to a maximum limit of 500 jobs.
  3. If queue depth reaches 500, new manual scan requests return HTTP 429 Retry-After (`NFR-009`).
  4. Kubernetes HPA triggers worker pod autoscaling up to 50 pods (`NFR-010`).

---

## 6. Security Architecture & Data Isolation

### 6.1 Cryptographic Webhook Authentication
- Inbound webhooks must be verified using HMAC-SHA256 signature algorithm against `GITHUB_WEBHOOK_SECRET`:
  $$\text{HMAC}_{\text{sha256}}(\text{secret}, \text{raw\_payload}) == \text{X-Hub-Signature-256}$$
- Verification occurs in API Gateway middleware before any JSON parsing or database lookups occur (`NFR-005`).

### 6.2 Secrets Management
- Application secrets (`GITHUB_APP_PRIVATE_KEY`, `ANTHROPIC_API_KEY`, `DATABASE_URL`) are injected into runtime containers via environment variables sourced from AWS KMS / HashiCorp Vault.
- Structlog log processors strictly redact keys matching sensitive parameter patterns (`*key*`, `*secret*`, `*token*`, `*auth*`) (`NFR-005`).

### 6.3 Database Tenant Isolation
- Multi-tenancy is enforced via row-level isolation. Every table schema contains `organization_id UUID NOT NULL REFERENCES organizations(id)`.
- SQLAlchemy async repository layer automatically injects `.where(Entity.organization_id == current_tenant_id)` into every SELECT, UPDATE, and DELETE query (`FR-001`, `NFR-007`).

---

## 7. Software Architecture Layering Preview (Clean Architecture)

Implementation starting in Phase 3+ MUST strictly follow Clean Architecture layering:
1. `interface/` (API Routers, Webhook Receivers, Celery Worker entrypoints)
2. `application/` (Use Cases / Service Layer: e.g. `TriggerPRReviewUseCase`)
3. `domain/` (Entities, Value Objects, Port Interfaces: `AIProviderPort`, `RepositoryPort`)
4. `infrastructure/` (Database Repositories, Anthropic SDK Adapter, GitHub API Adapter)

Dependency Direction Rule: `interface -> application -> domain <- infrastructure` (`NFR-001`).

---

## 8. Design Review Checklist & Traceability Mapping

| Phase 1 Requirement ID | Covered in System Design Section | Design Solution Summary |
|---|---|---|
| **FR-001** | Section 2.1, 2.9, 6.3 | Scoped DB models & API tenancy filters |
| **FR-002** | Section 2.1 | GitHub OAuth SSO router & JWT manager |
| **FR-003** | Section 2.9 | Redis token blacklisting & session store |
| **FR-004** | Section 2.2, 2.9 | GitHub App installation handler & credentials scope |
| **FR-005** | Section 2.2, 5.1, 6.1 | HMAC-SHA256 validation & Redis `SETNX` idempotency |
| **FR-006** | Section 2.8, 3.1 | GitHub Checks API & Statuses adapter |
| **FR-007** | Section 2.1, 3.2 | Repository sync service & PostgreSQL metadata store |
| **FR-008** | Section 2.3, 3.2 | Repository LOC size tier classification & quota check |
| **FR-009** | Section 3.1 | Git unified diff parser & modified line context extraction |
| **FR-010** | Section 2.4, 3.2 | Sandboxed transient clone manager & directory purge |
| **FR-011** | Section 2.4, 3.1, 3.2 | Multi-linter concurrent execution runner |
| **FR-012** | Section 2.6 | Finding schema canonicalization & severity mapper |
| **FR-013** | Section 2.4, 5.2 | Degraded language handling & warning logging |
| **FR-014** | Section 2.5 | Hexagonal `AIProviderPort` & Anthropic Claude SDK adapter |
| **FR-015** | Section 2.5, 3.1 | Context-aware prompt builder & diff chunking |
| **FR-016** | Section 2.5 | Pydantic JSON schema output validator & retry logic |
| **FR-017** | Section 2.6 | Finding deduplicator on matching file/line coordinates |
| **FR-018** | Section 2.7 | Markdown report compiler & JSON compliance builder |
| **FR-019** | Section 2.1, 3.2 | Real-data SQL analytics endpoints & empty state handler |
| **FR-020** | Section 2.1 | Suggestion feedback recorder & agreement metrics query |
| **FR-021** | Section 2.8, 3.3 | Multi-channel notification dispatcher (Slack/Email/PR) |
| **FR-022** | Section 2.1 | RBAC middleware enforcing Admin/Reviewer/Dev/Viewer |
| **NFR-001** | Section 1, 7 | Clean Architecture layering & PEP8/ESLint rules |
| **NFR-002** | Section 2.1 | p95 <300ms read API target & index optimization |
| **NFR-003** | Section 2.3, 3.1, 3.2 | Job SLA targets by repo tier (Small <2m, Med <5m) |
| **NFR-004** | Section 2.2, 5.1 | Webhook ingestion 200 req/sec & <50ms processing |
| **NFR-005** | Section 6.1, 6.2 | Secrets KMS/Vault encryption & log redaction |
| **NFR-006** | Section 2.2 | Minimal GitHub App permission scopes |
| **NFR-007** | Section 2.9, 6.3 | Organization ID row-level DB scoping |
| **NFR-008** | Section 2.5 | PII scrubber for prompts & GDPR code hard-deletion |
| **NFR-009** | Section 2.3, 5.3 | Concurrency quotas per tenant tier & queue throttling |
| **NFR-010** | Section 2.3, 5.3 | Celery worker Kubernetes HPA on queue depth |
| **NFR-011** | Section 2.1, 2.9 | 99.9% uptime target & DB replica failover |
| **NFR-012** | Section 2.5, 5.2 | Exponential backoff, full jitter & circuit breaker |
| **NFR-013** | Section 2.1, 6.2 | Structured JSON logging with `X-Request-ID` |
| **NFR-014** | Section 2.9 | SOC 2 Type II immutable `audit_logs` table |
