# Requirements Traceability Matrix

## 1. Overview
This document provides complete, bidirectional traceability mapping between all functional requirements (`FR-001` to `FR-022`) and non-functional requirements (`NFR-001` to `NFR-014`) to their implementing phase(s) across the 32-phase master development plan.

---

## 2. Functional Requirements Traceability Matrix

| Requirement ID | Domain | Requirement Title | Target Implementing Phase(s) | Phase Name(s) |
|---|---|---|---|---|
| **FR-001** | Auth | Multi-Tenant Organization Hierarchy | Phase 7, Phase 8 | Database & Data Layer, Auth & Multi-Tenancy |
| **FR-002** | Auth | GitHub OAuth SSO & Authentication | Phase 8, Phase 24 | Auth & Multi-Tenancy, Frontend Auth UI |
| **FR-003** | Auth | Session Management & Token Revocation | Phase 8 | Auth & Multi-Tenancy |
| **FR-004** | GitHub Integration | GitHub App Installation & Authorization | Phase 10, Phase 11 | GitHub Integration, Repository Management |
| **FR-005** | GitHub Integration | Inbound Webhook Processing & HMAC | Phase 10, Phase 15 | GitHub Integration, Review Job Orchestration |
| **FR-006** | GitHub Integration | GitHub Checks API & Status Synchronization | Phase 10, Phase 18 | GitHub Integration, Notification System |
| **FR-007** | Scanning | Repository Synchronization & Discovery | Phase 11, Phase 25 | Repository Management, Frontend Repo UI |
| **FR-008** | Scanning | Size Classification & Quota Enforcement | Phase 11, Phase 12 | Repository Management, Scanning Engine |
| **FR-009** | Scanning | Incremental PR Diff Extraction | Phase 12 | Scanning Engine |
| **FR-010** | Scanning | Full Repository Shallow Scanning | Phase 12 | Scanning Engine |
| **FR-011** | Static Analysis | Multi-Linter Execution Orchestration | Phase 13 | Static Analysis Engine |
| **FR-012** | Static Analysis | Finding Canonicalization & Severity Mapping | Phase 13, Phase 16 | Static Analysis Engine, Finding Aggregation |
| **FR-013** | Static Analysis | Graceful Degraded Language Handling | Phase 13 | Static Analysis Engine |
| **FR-014** | AI Review | Pluggable AI Provider Abstraction | Phase 3, Phase 14 | Software Architecture, AI Review Engine |
| **FR-015** | AI Review | Context-Aware Prompt Construction | Phase 14 | AI Review Engine |
| **FR-016** | AI Review | Structured AI Finding Validation | Phase 14, Phase 16 | AI Review Engine, Finding Aggregation |
| **FR-017** | Reporting | Finding Deduplication & Aggregation | Phase 16 | Finding & Report Aggregation |
| **FR-018** | Reporting | Multi-Format Review Report Generation | Phase 16, Phase 26 | Finding & Report Aggregation, Frontend Report UI |
| **FR-019** | Dashboard | Code Quality & Security Trend Metrics API | Phase 17, Phase 27 | Dashboard API, Frontend Dashboard UI |
| **FR-020** | Dashboard | Reviewer vs. AI Agreement Metrics | Phase 17, Phase 27 | Dashboard API, Frontend Dashboard UI |
| **FR-021** | Notifications | Multi-Channel Event Notifications | Phase 18 | Notification System |
| **FR-022** | Admin | Role-Based Access Control Enforcement | Phase 9, Phase 24 | Role-Based Access Control, Frontend Auth UI |

---

## 3. Non-Functional Requirements Traceability Matrix

| Requirement ID | Category | Requirement Title | Target Implementing Phase(s) | Phase Name(s) |
|---|---|---|---|---|
| **NFR-001** | Code Quality | Code Quality Standards & Architectural Governance | Phase 3, Phase 4, Phase 29 | Software Architecture, Folder Structure, CI/CD |
| **NFR-002** | Performance | API Latency & Response Time SLA (<300ms p95) | Phase 5, Phase 17, Phase 32 | Backend Setup, Dashboard API, Production Readiness |
| **NFR-003** | Performance | Review Job Processing SLA by Repo Size Tier | Phase 12, Phase 15, Phase 32 | Scanning Engine, Job Orchestration, Readiness |
| **NFR-004** | Performance | Inbound Webhook Ingestion Throughput | Phase 10, Phase 15 | GitHub Integration, Job Orchestration |
| **NFR-005** | Security | Secrets Storage & Zero-Plaintext Policy | Phase 5, Phase 20 | Backend Setup, Security Enforcement |
| **NFR-006** | Security | Least-Privilege GitHub Permission Scopes | Phase 10 | GitHub Integration |
| **NFR-007** | Security | Tenant Data Isolation at Rest and in Memory | Phase 7, Phase 8 | Database & Data Layer, Auth & Multi-Tenancy |
| **NFR-008** | Security / Compliance | GDPR Compliance & PII Minimization | Phase 14, Phase 20, Phase 32 | AI Review, Audit Logging, Production Readiness |
| **NFR-009** | Scalability | Organization Tier Concurrent Review Quotas | Phase 15, Phase 19 | Job Orchestration, Rate Limiting & Resilience |
| **NFR-010** | Scalability | Horizontal Worker Autoscaling | Phase 15, Phase 28 | Job Orchestration, Containerization & Infra |
| **NFR-011** | Reliability | High Availability & Uptime Target (99.9%) | Phase 28, Phase 30 | Containerization & Infra, Observability |
| **NFR-012** | Reliability | Resilience, Exponential Backoff, & Circuit Breaking | Phase 14, Phase 19 | AI Review Engine, Rate Limiting & Resilience |
| **NFR-013** | Observability | Structured JSON Logging & Request Tracing | Phase 5, Phase 30 | Backend Setup, Observability & Monitoring |
| **NFR-014** | Auditability | SOC 2 Type II Immutable Audit Logging | Phase 20 | Audit Logging & Security Enforcement |

---

## 4. Phase-to-Requirement Implementation Mapping

| Phase # | Phase Name | Mapped FRs / NFRs | Primary Focus Areas |
|---|---|---|---|
| **Phase 1** | Requirement Analysis | FR-001 to FR-022, NFR-001 to NFR-014 | Specification baseline, Personas, Glossary, Traceability Matrix |
| **Phase 2** | System Design | FR-001 to FR-022, NFR-001 to NFR-014 | Component architecture, sequence diagrams, job state machine |
| **Phase 3** | Software Architecture | FR-014, NFR-001 | Clean Architecture, DI, Repository Pattern, Coding Standards |
| **Phase 4** | Folder Structure | NFR-001 | Monorepo scaffold, import-linter, linters, tooling |
| **Phase 5** | Backend Setup | NFR-002, NFR-005, NFR-013 | FastAPI application factory, Async DB pool, Structlog |
| **Phase 6** | Frontend Setup | NFR-001 | React/TS scaffold, Vite, TanStack Query, UI layout |
| **Phase 7** | Database & Data Layer | FR-001, NFR-007 | SQLAlchemy async models, Alembic migrations, tenancy filters |
| **Phase 8** | Auth & Multi-Tenancy | FR-001, FR-002, FR-003, NFR-007 | GitHub OAuth SSO, JWT/Refresh tokens, Redis session store |
| **Phase 9** | Role-Based Access Control | FR-022 | RBAC permissions engine, role verification middleware |
| **Phase 10** | GitHub Integration | FR-004, FR-005, FR-006, NFR-004, NFR-006 | GitHub App, Webhook HMAC receiver, Checks API client |
| **Phase 11** | Repository Management | FR-004, FR-007, FR-008 | Repository sync, size tier classification, quota rules |
| **Phase 12** | Scanning Engine | FR-008, FR-009, FR-010, NFR-003 | Shallow cloning, git diff parser, monorepo context extractor |
| **Phase 13** | Static Analysis Engine | FR-011, FR-012, FR-013 | Ruff, Bandit, Semgrep, ESLint multi-linter runners |
| **Phase 14** | AI Review Engine | FR-014, FR-015, FR-016, NFR-008, NFR-012 | Anthropic Claude SDK, context prompt builder, Pydantic validation |
| **Phase 15** | Review Job Orchestration | FR-005, FR-008, NFR-003, NFR-004, NFR-009, NFR-010 | Celery state machine pipeline, Redis queues, worker pool |
| **Phase 16** | Finding & Report Aggregation | FR-012, FR-016, FR-017, FR-018 | Finding deduplication, line mapping, Markdown/JSON reports |
| **Phase 17** | Dashboard API & Analytics | FR-019, FR-020, NFR-002 | Code quality trend endpoints, AI agreement rate queries |
| **Phase 18** | Notification System | FR-006, FR-021 | Multi-channel dispatcher (Slack webhooks, email, PR comments) |
| **Phase 19** | Rate Limiting & Resilience | NFR-009, NFR-012 | Token bucket rate limiting, circuit breaker, exponential backoff |
| **Phase 20** | Audit Logging & Compliance | NFR-005, NFR-008, NFR-014 | Immutable audit log table, PII scrubber, SOC 2 readiness |
| **Phase 21** | Unit & Integration Testing | All FRs/NFRs | Pytest async unit/integration tests, in-memory repository fakes |
| **Phase 22** | End-to-End Testing | All FRs/NFRs | Playwright E2E testing for full review flow |
| **Phase 23** | Frontend Core UI | FR-018, FR-019 | Reusable design system, tables, badges, empty states |
| **Phase 24** | Frontend Auth & Org UI | FR-002, FR-022 | Login screen, organization setup, RBAC user management |
| **Phase 25** | Frontend Repo UI | FR-007 | Repository list, size tier badge, manual scan trigger button |
| **Phase 26** | Frontend Report UI | FR-018 | Interactive PR diff viewer, inline finding cards, code replacement |
| **Phase 27** | Frontend Dashboard UI | FR-019, FR-020 | Quality trend charts (Recharts), AI agreement metrics |
| **Phase 28** | Containerization & Infra | NFR-010, NFR-011 | Dockerfile, Docker Compose, Kubernetes manifests, HPA |
| **Phase 29** | CI/CD Pipeline | NFR-001 | GitHub Actions workflows for lint, test, build, deploy |
| **Phase 30** | Observability & Monitoring | NFR-011, NFR-013 | Prometheus metrics exporter, Grafana dashboard, structlog |
| **Phase 31** | Documentation & OpenAPI | All FRs/NFRs | OpenAPI/Swagger specs, user guides, API docs |
| **Phase 32** | Production Readiness | NFR-002, NFR-003, NFR-008 | Production hardening, load benchmarks, SOC2/GDPR audit |
