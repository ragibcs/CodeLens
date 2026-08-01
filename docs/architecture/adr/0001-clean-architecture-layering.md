# ADR 0001: Adoption of Clean Architecture Layering

- **Status**: Accepted
- **Date**: 2026-08-01
- **Deciders**: Solution Architect, Senior Staff Software Engineer

---

## 1. Context & Problem Statement

The AI Code Review Platform requires a robust, scalable backend architecture capable of handling multi-tenant code reviews, asynchronous background scanning pipelines, deterministic static analysis tools, and non-deterministic AI language model interactions.

Without strict architectural boundaries, business logic risks becoming tightly coupled to specific web frameworks (FastAPI), ORMs (SQLAlchemy), background queues (Celery), or external AI SDKs (Anthropic). This coupling would create major maintainability risks:
1. Swapping or upgrading external providers (e.g. changing AI model vendor or task queue) would require widespread modifications to core business logic.
2. Unit testing business logic in isolation would be difficult, requiring complex database and network mocking.
3. Parallel development across engineering teams would lead to merge conflicts and hidden cross-module dependencies.

---

## 2. Decision

We decide to adopt **Clean Architecture (Hexagonal Architecture / Ports & Adapters)** across all backend modules, dividing the system into four discrete, concentric layers:

1. **Domain Layer (`src/app/domain/`)**: Pure Python domain entities, value objects, domain exceptions, and abstract interface ports. Absolutely zero framework or I/O imports.
2. **Application Layer (`src/app/application/`)**: Application use cases implementing business orchestration (Command/Query pattern: single public `execute` method per use case).
3. **Infrastructure Layer (`src/app/infrastructure/`)**: Concrete implementations of domain ports (SQLAlchemy ORM repositories, Anthropic API SDK adapters, Redis queues, Structlog loggers).
4. **Interface Layer (`src/app/interface/`)**: Entrypoint controllers (FastAPI routers, GitHub webhook receivers, Celery worker tasks).

### Inward Dependency Enforcement Rule
Source code dependencies MUST point inward ONLY: `interface -> application -> domain <- infrastructure`. This rule will be strictly enforced in CI via `import-linter` rules configured in Phase 4.

---

## 3. Consequences & Trade-offs

### Positive Consequences:
- **Framework & Vendor Decoupling**: Business logic is completely isolated from FastAPI, SQLAlchemy, and Anthropic SDKs. External infrastructure can be upgraded or swapped with zero impact on core domain entities.
- **High Testability**: Use cases and domain logic can be unit-tested in milliseconds using pure Python in-memory fake repositories (`NFR-001`).
- **Parallel Development**: Teams working on static analysis, AI reasoning, or API routers can work independently behind defined domain interfaces without merge conflicts.

### Negative Consequences / Trade-offs:
- **Increased File Count & Boilerplate**: Requires creating explicit interface protocols, DTOs, and mapper classes between ORM models and domain entities.
- **Learning Curve**: Engineers unfamiliar with Clean Architecture must strictly adhere to layering rules and composition root dependency injection.

---

## 4. Requirement Traceability
- **Phase 1 Requirements**: `NFR-001` (Code Quality Standards & Architectural Governance).
- **Phase 2 Design**: System Design Section 7.
