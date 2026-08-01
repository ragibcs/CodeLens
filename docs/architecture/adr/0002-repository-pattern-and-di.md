# ADR 0002: Mandatory Repository Pattern & Constructor Dependency Injection

- **Status**: Accepted
- **Date**: 2026-08-01
- **Deciders**: Solution Architect, Senior Staff Software Engineer

---

## 1. Context & Problem Statement

In enterprise SaaS platforms, persistence operations (database queries, transactions, ORM sessions) can easily leak into web controllers or business services. Direct SQL queries or ORM session calls inside use cases create several critical risks:
1. **Multi-Tenant Leakage**: Forgetting an `organization_id` check in a raw SQL or inline ORM query introduces cross-tenant data leakage vulnerabilities (`NFR-007`).
2. **Full-Table Load Vulnerabilities**: Use cases fetching collections without enforced pagination risk exhausting server memory under production scale (`NFR-001`).
3. **Inability to Double**: Coupling business logic to SQLAlchemy session objects prevents fast unit testing without spinning up a live PostgreSQL database.

---

## 2. Decision

We decide to mandate two architectural patterns for all data access and service composition:

### 1. Abstract Repository Pattern
Every persistence-touching use case MUST depend strictly on an abstract Python interface (`typing.Protocol` or `abc.ABC`) defined in `domain/repositories/`.
- Concrete implementations (`SQLAlchemyReviewJobRepository`) reside exclusively in `infrastructure/persistence/`.
- Repository interface contracts MUST enforce pagination (`Page[T]`) and async streaming (`AsyncGenerator[T, None]`) for multi-record queries to eliminate full-table loads by design.

### 2. Constructor-Based Dependency Injection & Shared Composition Root
- All use cases and infrastructure adapters receive their dependencies exclusively through class constructors.
- Dependencies are wired together in a centralized composition root (`src/app/infrastructure/di/container.py`).
- Both FastAPI routers and Celery background workers MUST share the same composition root functions, ensuring business logic execution remains identical regardless of entrypoint (`NFR-001`).

---

## 3. Consequences & Trade-offs

### Positive Consequences:
- **Tenant Isolation Safety**: Repository implementations enforce automatic row-level tenant filtering (`.where(Entity.organization_id == current_tenant_id)`), preventing cross-tenant leakage centrally (`NFR-007`).
- **Memory Safety**: Enforced pagination contracts eliminate un-paginated DB queries by construction.
- **In-Memory Unit Testing**: Allows fast, reliable unit tests using in-memory Python fakes (`FakeReviewJobRepository`).

### Negative Consequences / Trade-offs:
- **Abstraction Overhead**: Simple CRUD endpoints require an abstract protocol, a concrete ORM repository, and mapping methods between ORM models and domain entities.

---

## 4. Requirement Traceability
- **Phase 1 Requirements**: `FR-001` (Multi-Tenant Isolation), `NFR-001` (Code Quality Standards), `NFR-007` (Data Isolation).
- **Phase 2 Design**: System Design Section 2.9 & Section 6.3.
