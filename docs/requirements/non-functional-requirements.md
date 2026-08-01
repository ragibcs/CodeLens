# Non-Functional Requirements Specification

## 1. Document Overview
This document defines the non-functional requirements (NFRs) for the **AI Code Review Platform**. Every requirement is given a unique identifier (`NFR-XXX`), categorized by operational domain, and mapped to the master 32-phase implementation plan.

---

## 2. Mandatory Code Quality & Architectural Standards

### NFR-001: Code Quality Standards & Architectural Governance
- **Category**: Code Quality Standards
- **Description**: All software produced across all implementation phases MUST strictly conform to enterprise software engineering standards and architectural principles:
  1. **Architectural Pattern**: Clean Architecture / Hexagonal Architecture (Ports and Adapters), enforcing inward dependency rules (`Interface -> Application -> Domain <- Infrastructure`).
  2. **Design Principles**: SOLID (Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion), DRY (Don't Repeat Yourself), KISS (Keep It Simple, Stupid), and YAGNI (You Aren't Gonna Need It).
  3. **Data Access & Business Logic**: Repository Pattern for all persistence logic, backed by explicit Application Service Layers. Direct raw SQL execution inside API controllers or business logic is strictly prohibited.
  4. **Dependency Injection**: Constructor-based Dependency Injection throughout backend (FastAPI `Depends`) and frontend composition roots.
  5. **Type Safety & Hints**: 100% full type hints on all backend Python code targeting `mypy --strict`; strict TypeScript mode on frontend targeting zero implicit `any`.
  6. **Style & Linting**: Backend MUST comply with PEP8, formatted via Black, isort, and Ruff. Frontend MUST comply with ESLint (Airbnb TypeScript ruleset) and Prettier.
- **Verification Method**: Automated CI linter gates (Phase 4, Phase 20, Phase 29).
- **Traceability**: Phase 3 (Software Architecture), Phase 4 (Folder Structure), Phase 29 (CI/CD Pipeline)

---

## 3. Category 1: Performance & Service Level Agreements (SLAs)

### NFR-002: API Latency & Response Time SLA
- **Category**: Performance
- **Description**: Read-only API endpoints (e.g., fetching scan history, retrieving findings, fetching dashboard summaries) MUST respond with a 95th percentile (p95) latency of less than 300 milliseconds under nominal load (up to 500 concurrent requests/sec).
- **Verification Method**: Automated load testing via Locust/k6 in Phase 32.
- **Traceability**: Phase 5 (Backend Setup), Phase 17 (Dashboard API), Phase 32 (Production Readiness)

### NFR-003: Review Job Processing SLA by Repository Size Tier
- **Category**: Performance
- **Description**: Review job completion (cloning, static analysis, AI analysis, report generation, and notification dispatch) MUST adhere to target SLAs based on repository size tier:
  1. **Small Tier** (<10,000 LOC / <100 files): p95 completion < 2 minutes.
  2. **Medium Tier** (10,000 - 100,000 LOC): p95 completion < 5 minutes.
  3. **Large Tier** (100,000 - 500,000 LOC): p95 completion < 15 minutes.
  4. **Monorepo Tier** (>500,000 LOC): p95 completion < 30 minutes (with file exclusion rules applied).
- **Verification Method**: Async worker benchmarks during scan pipeline execution.
- **Traceability**: Phase 12 (Scanning Engine), Phase 15 (Review Job Orchestration), Phase 32 (Production Readiness)

### NFR-004: Inbound Webhook Ingestion Throughput
- **Category**: Performance
- **Description**: The GitHub webhook receiver endpoint MUST handle a sustained throughput of 200 incoming webhooks per second per application instance, completing signature verification and Redis queue push within <50ms (p99).
- **Verification Method**: High-throughput HTTP benchmark testing against webhook receiver.
- **Traceability**: Phase 10 (GitHub Integration), Phase 15 (Review Job Orchestration)

---

## 4. Category 2: Security & Data Protection

### NFR-005: Cryptographic Secrets Storage & Zero-Plaintext Policy
- **Category**: Security
- **Description**: Secrets (GitHub App private keys, GitHub OAuth client secrets, Anthropic API keys, database credentials) MUST NEVER be logged, stored in source control, or persisted in plaintext. Secrets at rest MUST be encrypted using AES-256-GCM authenticated encryption managed via AWS KMS or HashiCorp Vault.
- **Verification Method**: Automated secret scanning (Gitleaks/TruffleHog) in CI + security code review.
- **Traceability**: Phase 5 (Backend Setup), Phase 20 (Security Enforcement)

### NFR-006: Least-Privilege GitHub Permission Scopes
- **Category**: Security
- **Description**: The GitHub App integration MUST request strictly the minimum set of permissions required for execution (`pull_requests:read/write`, `contents:read`, `checks:write`, `statuses:read/write`, `metadata:read`). Admin or organization-level write permissions are strictly prohibited.
- **Verification Method**: GitHub App manifest audit.
- **Traceability**: Phase 10 (GitHub Integration)

### NFR-007: Tenant Data Isolation at Rest and in Memory
- **Category**: Security
- **Description**: Multi-tenant data isolation MUST be guaranteed at the database level. Every SQL query MUST include `WHERE organization_id = :org_id` clauses, enforced via ORM query filters and verified by tenant cross-talk integration tests.
- **Verification Method**: Automated multi-tenant security test suite.
- **Traceability**: Phase 7 (Database & Data Layer), Phase 8 (Auth & Multi-Tenancy)

### NFR-008: GDPR Compliance & PII Minimization in Code Scanning
- **Category**: Security / Compliance
- **Description**: Source code snippets, commit messages, and author email addresses extracted during reviews MUST be processed in compliance with GDPR. PII (e.g. author emails) MUST be hashed or scrubbed before sending to external LLM endpoints. Code snippets stored in database or object storage MUST support automated hard deletion upon user/tenant request (Right to be Forgotten).
- **Verification Method**: PII scrubber unit tests + data deletion endpoint audit.
- **Traceability**: Phase 14 (AI Review Engine), Phase 20 (Audit Logging & Compliance), Phase 32 (Production Readiness)

---

## 5. Category 3: Scalability & Resource Allocation

### NFR-009: Organization Tier Concurrent Review Quotas
- **Category**: Scalability
- **Description**: The review job orchestrator MUST enforce tenant-level concurrency limits to prevent resource exhaustion:
  1. **Standard Tier**: Maximum 5 concurrent active review jobs.
  2. **Enterprise Tier**: Maximum 25 concurrent active review jobs.
  3. Additional review jobs above tenant limits MUST queue gracefully in Redis without rejecting requests.
- **Verification Method**: Rate limiting & queue throttling integration tests.
- **Traceability**: Phase 15 (Review Job Orchestration), Phase 19 (Rate Limiting & Resilience)

### NFR-010: Horizontal Worker Autoscaling
- **Category**: Scalability
- **Description**: Celery background worker pools MUST autoscale horizontally based on Redis queue depth metrics. When queue depth exceeds 50 pending jobs for >2 minutes, Kubernetes Horizontal Pod Autoscaler (HPA) MUST spawn additional worker pods up to a configured maximum (50 workers).
- **Verification Method**: Kubernetes HPA simulation testing.
- **Traceability**: Phase 15 (Review Job Orchestration), Phase 28 (Containerization & Infra)

---

## 6. Category 4: Reliability & Availability

### NFR-011: High Availability & Uptime Target
- **Category**: Reliability
- **Description**: The core platform API and webhook receiver MUST achieve 99.9% uptime availability (excluding scheduled maintenance windows), corresponding to <43.8 minutes of unplanned downtime per month.
- **Verification Method**: Continuous uptime monitoring and alert SLA checks.
- **Traceability**: Phase 28 (Infrastructure), Phase 30 (Observability & Monitoring)

### NFR-012: Resilience, Exponential Backoff, & Circuit Breaking
- **Category**: Reliability
- **Description**: All outbound integrations (GitHub API, Anthropic API, Slack Webhooks) MUST implement exponential backoff retry algorithms with full jitter and circuit breakers. When an external API returns HTTP 429 (Rate Limited) or 5xx server errors, the system MUST pause calls to that provider for a configurable cooldown window.
- **Verification Method**: Fault-injection testing (Chaos Engineering / Mocks).
- **Traceability**: Phase 14 (AI Review Engine), Phase 19 (Error Handling & Resilience)

---

## 7. Category 5: Observability & Auditability

### NFR-013: Structured JSON Logging & Request Tracing
- **Category**: Observability
- **Description**: All backend logs MUST be emitted in structured JSON format via `structlog`, including mandatory contextual fields: `timestamp` (ISO-8601), `level`, `request_id` (UUIDv4 correlation ID), `organization_id`, `user_id`, `event`, and `module`.
- **Verification Method**: Log schema validation testing.
- **Traceability**: Phase 5 (Backend Setup), Phase 30 (Observability & Monitoring)

### NFR-014: SOC 2 Type II Immutable Audit Logging
- **Category**: Auditability
- **Description**: The platform MUST maintain an immutable audit trail (`audit_logs` table) recording all administrative and security actions: user logins, role changes, GitHub App installations, repository rule modifications, and report exports. Audit records MUST be write-once and retained for a minimum of 365 days.
- **Verification Method**: Audit logging integration tests.
- **Traceability**: Phase 20 (Audit Logging & Compliance)

---

## 8. Summary Table of Non-Functional Requirements (NFR-001 to NFR-014)

| Requirement ID | Category | Short Title | Implementing Phase(s) |
|---|---|---|---|
| NFR-001 | Code Quality | Code Quality Standards & Architectural Governance | Phase 3, Phase 4, Phase 29 |
| NFR-002 | Performance | API Latency & Response Time SLA (<300ms p95) | Phase 5, Phase 17, Phase 32 |
| NFR-003 | Performance | Review Job Processing SLA by Repo Size Tier | Phase 12, Phase 15, Phase 32 |
| NFR-004 | Performance | Inbound Webhook Ingestion Throughput (200 req/s) | Phase 10, Phase 15 |
| NFR-005 | Security | Secrets Storage & Zero-Plaintext Policy | Phase 5, Phase 20 |
| NFR-006 | Security | Least-Privilege GitHub Permission Scopes | Phase 10 |
| NFR-007 | Security | Tenant Data Isolation at Rest and in Memory | Phase 7, Phase 8 |
| NFR-008 | Security / Compliance | GDPR Compliance & PII Minimization | Phase 14, Phase 20, Phase 32 |
| NFR-009 | Scalability | Organization Tier Concurrent Review Quotas | Phase 15, Phase 19 |
| NFR-010 | Scalability | Horizontal Worker Autoscaling | Phase 15, Phase 28 |
| NFR-011 | Reliability | High Availability & Uptime Target (99.9%) | Phase 28, Phase 30 |
| NFR-012 | Reliability | Resilience, Exponential Backoff, & Circuit Breaking | Phase 14, Phase 19 |
| NFR-013 | Observability | Structured JSON Logging & Request Tracing | Phase 5, Phase 30 |
| NFR-014 | Auditability | SOC 2 Type II Immutable Audit Logging | Phase 20 |
