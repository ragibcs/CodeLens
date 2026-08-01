# Backend Software Architecture Specification

## 1. Executive Summary & Architectural Principles

This document defines the binding software architecture for the backend of the **AI Code Review Platform**. It establishes the Clean Architecture (Hexagonal Architecture / Ports & Adapters) layering rules, dependency boundaries, Dependency Injection (DI) strategy, and Repository Pattern contracts that MUST be obeyed across all implementation phases.

### Core Architectural Mandates:
1. **Inward Dependency Rule**: Source code dependencies MUST point inward only: `interface -> application -> domain <- infrastructure`.
2. **Domain Isolation**: The `domain` layer MUST remain 100% pure Python with ZERO external framework, ORM (SQLAlchemy), HTTP (FastAPI), or I/O imports (`NFR-001`).
3. **Constructor-Based Dependency Injection**: All application use cases and infrastructure adapters receive dependencies explicitly via constructor parameters. Direct instantiation of infrastructure objects inside business logic is strictly prohibited.
4. **Single-Purpose Use Cases**: Every use case in the `application` layer implements exactly one public method (`execute` or `__call__`), conforming to the Command/Query Separation (CQS) pattern.

---

## 2. The Four Architecture Layers

```
+-----------------------------------------------------------------------------------+
| INTERFACE LAYER                                                                   |
| (FastAPI Routers, Webhook Handlers, Celery Worker Entrypoints, CLI)               |
+-----------------------------------------+-----------------------------------------+
                                          | (depends on)
                                          v
+-----------------------------------------------------------------------------------+
| APPLICATION LAYER                                                                 |
| (Use Cases, Command Handlers, Query Services, DTOs)                               |
+-----------------------------------------+-----------------------------------------+
                                          | (depends on)
                                          v
+-----------------------------------------------------------------------------------+
| DOMAIN LAYER                                                                      |
| (Entities, Value Objects, Domain Events, Repository & Port Interfaces)            |
+-----------------------------------------------------------------------------------+
                                          ^
                                          | (implements interfaces)
+-----------------------------------------+-----------------------------------------+
| INFRASTRUCTURE LAYER                                                              |
| (SQLAlchemy ORM, Postgres Repos, Anthropic Adapter, Redis Queue, Structlog)      |
+-----------------------------------------------------------------------------------+
```

### 2.1 Domain Layer (`src/app/domain/`)
- **Contents**: Pure domain entities (`ReviewJob`, `Finding`, `Repository`, `Organization`), Value Objects (`Severity`, `SizeTier`), Domain Exceptions (`TenantIsolationError`, `JobNotFoundError`), and Abstract Interface Ports (`AIProviderPort`, `ReviewJobRepositoryPort`, `NotificationPort`).
- **Dependencies**: None. Standard Python library typing (`typing.Protocol`, `abc.ABC`, `dataclasses`, `enum`) ONLY.
- **Rule**: Absolutely no imports of SQLAlchemy, FastAPI, Celery, Pydantic, or external SDKs.

### 2.2 Application Layer (`src/app/application/`)
- **Contents**: Business use cases (`TriggerRepositoryScanUseCase`, `AggregateFindingsUseCase`, `FetchTenantAnalyticsUseCase`), Data Transfer Objects (DTOs), and Command/Query definitions.
- **Dependencies**: Depends strictly on `domain`.
- **Rule**: Every use case exposes exactly one public method: `async def execute(self, command: TriggerScanCommand) -> ReviewJobDTO:`.

### 2.3 Infrastructure Layer (`src/app/infrastructure/`)
- **Contents**: Concrete adapters implementing domain ports: SQLAlchemy 2.0 async repositories (`SQLAlchemyReviewJobRepository`), Anthropic API SDK adapter (`AnthropicClaudeAdapter`), GitHub REST/GraphQL adapter (`GitHubAPIAdapter`), Redis task queues, Structlog loggers, and Pydantic Settings loaders.
- **Dependencies**: Implements interfaces defined in `domain`; uses external libraries and ORMs.
- **Rule**: Infrastructure code is plugged into the system at the Composition Root; no infrastructure module is ever imported directly by `domain` or `application`.

### 2.4 Interface Layer (`src/app/interface/`)
- **Contents**: FastAPI REST API routers (`src/app/interface/api/v1/`), GitHub Webhook Endpoint receivers, Celery worker task definitions (`src/app/interface/workers/`), and Request/Response Pydantic schemas.
- **Dependencies**: Depends on `application` use cases and `domain` DTOs.
- **Rule**: Controllers MUST remain lean (thin controllers): extract HTTP parameters, invoke application use case, return JSON response envelope. Zero business logic inside routers.

---

## 3. Dependency Injection Strategy & Composition Root

### 3.1 Constructor Injection Standard
Dependencies MUST be declared as interface types in class constructors:

```python
# GOOD: Depends on domain interface via constructor
class TriggerRepositoryScanUseCase:
    def __init__(
        self,
        job_repo: ReviewJobRepositoryPort,
        ai_provider: AIProviderPort,
        logger: LoggerPort,
    ) -> None:
        self._job_repo = job_repo
        self._ai_provider = ai_provider
        self._logger = logger
```

### 3.2 Centralized Composition Root
The composition root (`src/app/infrastructure/di/container.py`) instantiates concrete infrastructure adapters and injects them into use cases.

```python
# Shared Composition Root used by both FastAPI and Celery
def build_trigger_scan_use_case(
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> TriggerRepositoryScanUseCase:
    job_repo = SQLAlchemyReviewJobRepository(session)
    ai_provider = AnthropicClaudeAdapter(api_key=settings.ANTHROPIC_API_KEY)
    logger = StructlogAdapter()
    
    return TriggerRepositoryScanUseCase(
        job_repo=job_repo,
        ai_provider=ai_provider,
        logger=logger,
    )
```

### 3.3 Sharing Composition Root between API & Celery Workers
Background workers (`src/app/interface/workers/tasks.py`) MUST reuse the exact same composition root functions to instantiate use cases, ensuring zero business logic duplication between HTTP handlers and background queues (`NFR-001`).

---

## 4. Repository Pattern Contract

Every persistence-touching use case interacts with PostgreSQL exclusively through abstract repository protocols defined in `domain/repositories/`.

### 4.1 Mandatory Pagination & Streaming Contract
To prevent full-table load vulnerabilities by construction (`NFR-001`), repository interfaces MUST enforce pagination (`Page[T]`) and async generators (`AsyncGenerator[T, None]`) for queries returning multiple records:

```python
from typing import Protocol, AsyncGenerator, Optional
from uuid import UUID

class FindingRepositoryPort(Protocol):
    async def save(self, finding: Finding) -> Finding: ...
    
    async def get_by_id(self, finding_id: UUID, organization_id: UUID) -> Optional[Finding]: ...
    
    async def list_by_job_id(
        self, 
        job_id: UUID, 
        organization_id: UUID, 
        page: int = 1, 
        page_size: int = 50
    ) -> Page[Finding]: ...
    
    async def stream_by_repository(
        self, 
        repository_id: UUID, 
        organization_id: UUID
    ) -> AsyncGenerator[Finding, None]: ...
```

---

## 5. Multi-Repository Composition Edge Case Handling

When a complex use case requires multiple repositories (e.g., `ScanRepository` + `FindingRepository` + `NotificationPort`), the use case manages orchestration while individual repositories handle data operations.

### Unit of Work (UoW) Pattern Contract
To execute atomic transactions across multiple repositories, use cases accept a `UnitOfWorkPort`:

```python
class UnitOfWorkPort(Protocol):
    jobs: ReviewJobRepositoryPort
    findings: FindingRepositoryPort
    
    async def __aenter__(self) -> "UnitOfWorkPort": ...
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
```

---

## 6. Cross-Cutting Concerns Strategy

### 6.1 Configuration & Secrets Management
- All configuration access MUST go through an injected `SettingsPort` interface at the composition root.
- Scatterings of `os.environ` or direct `.env` file reads inside domain or application logic are strictly forbidden (`NFR-005`).

### 6.2 Logging & Tracing
- Logging is injected as `LoggerPort` wrapping `structlog`.
- `X-Request-ID` correlation IDs are injected into log contexts by API Gateway middleware and passed to Celery task metadata (`NFR-013`).

### 6.3 Exception Handling & Domain Error Mapping
- Domain layer defines domain-specific exceptions (`EntityNotFoundException`, `TenantAccessDeniedException`).
- API interface layer contains exception handlers mapping domain exceptions to standardized HTTP status codes (404 Not Found, 403 Forbidden, 429 Rate Limited).

---

## 7. Test-Doubling Strategy

- **Domain & Application Unit Tests**: Tested in complete isolation using pure Python in-memory fake repositories (`FakeReviewJobRepository`, `FakeAIProvider`). Zero DB or network calls; execution completed in milliseconds (`Phase 21`).
- **Infrastructure Integration Tests**: Tested against real PostgreSQL and Redis instances using `testcontainers-python` (`Phase 21`).

---

## 8. Illustrative Pseudocode: End-to-End Use Case

The following pseudocode illustrates the complete Clean Architecture flow for `TriggerRepositoryScanUseCase`:

```python
# 1. DOMAIN LAYER: Interface Port Definition (src/app/domain/ports/ai_provider.py)
from typing import Protocol
from dataclasses import dataclass

@dataclass(frozen=True)
class AIReviewRequest:
    diff_text: str
    language: str

class AIProviderPort(Protocol):
    async def analyze_diff(self, request: AIReviewRequest) -> list[dict]: ...


# 2. APPLICATION LAYER: Use Case Implementation (src/app/application/use_cases/trigger_scan.py)
@dataclass(frozen=True)
class TriggerScanCommand:
    organization_id: UUID
    repository_id: UUID
    commit_sha: str

class TriggerRepositoryScanUseCase:
    def __init__(
        self,
        uow: UnitOfWorkPort,
        ai_provider: AIProviderPort,
        logger: LoggerPort,
    ) -> None:
        self._uow = uow
        self._ai_provider = ai_provider
        self._logger = logger

    async def execute(self, command: TriggerScanCommand) -> ReviewJobDTO:
        self._logger.info("Executing trigger scan use case", repo_id=str(command.repository_id))
        
        async with self._uow as uow:
            # Domain Entity Creation & Tenancy Check
            job = ReviewJob.create(
                organization_id=command.organization_id,
                repository_id=command.repository_id,
                commit_sha=command.commit_sha
            )
            await uow.jobs.save(job)
            await uow.commit()

        return ReviewJobDTO.from_entity(job)


# 3. INFRASTRUCTURE LAYER: Concrete Adapter (src/app/infrastructure/external/anthropic_adapter.py)
class AnthropicClaudeAdapter(AIProviderPort):
    def __init__(self, api_key: str) -> None:
        self._client = AsyncAnthropic(api_key=api_key)

    async def analyze_diff(self, request: AIReviewRequest) -> list[dict]:
        # Outbound call to Anthropic Messages API
        response = await self._client.messages.create(
            model="claude-3-6-flash-20260301",
            max_tokens=2048,
            messages=[{"role": "user", "content": request.diff_text}]
        )
        return parse_structured_json(response)


# 4. INTERFACE LAYER: FastAPI Router (src/app/interface/api/v1/scans.py)
router = APIRouter()

@router.post("/repositories/{id}/scans", response_model=ReviewJobResponse)
async def trigger_scan(
    id: UUID,
    command: TriggerScanRequest,
    current_user: User = Depends(get_current_user),
    use_case: TriggerRepositoryScanUseCase = Depends(build_trigger_scan_use_case)
) -> ReviewJobResponse:
    dto = await use_case.execute(
        TriggerScanCommand(
            organization_id=current_user.organization_id,
            repository_id=id,
            commit_sha=command.commit_sha
        )
    )
    return ReviewJobResponse.from_dto(dto)
```
