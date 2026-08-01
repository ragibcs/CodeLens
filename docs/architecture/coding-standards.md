# Coding Standards & Engineering Conventions Specification

## 1. Executive Summary & Compliance Mandate

This document establishes the enforceable coding standards, formatting guidelines, linting targets, and architectural hygiene rules for the **AI Code Review Platform**.

All code submitted in subsequent implementation phases (Phase 4 through Phase 32) MUST strictly comply with these rules (`NFR-001`). Compliance is automatically enforced via CI/CD linter gates (`ruff`, `black`, `isort`, `mypy --strict`, `eslint`, `prettier`, `import-linter`).

---

## 2. Backend Python Standards (PEP8 & Clean Code)

### 2.1 Tooling & Formatting Rules
- **Python Version Target**: Python 3.12+
- **Code Formatter**: Black (Line length: 88 characters).
- **Import Sorter**: isort (`profile = "black"`).
- **Linter**: Ruff (enforcing PEP8, Pyflakes, pycodestyle, bugbear, and security rules).
- **Type Checking**: 100% full type hints on ALL functions, methods, and variables. Enforced via `mypy --strict` targeting zero untyped definitions or implicit `Any`.

### 2.2 Metrics & File Size Limits
- **Maximum File Length**: 300 lines per module (excluding docstrings). If a file exceeds 300 lines, it MUST be refactored into sub-modules.
- **Maximum Function Length**: 30 lines per function/method.
- **Maximum Cyclomatic Complexity**: 10 (enforced via Ruff `C901`).
- **Maximum Function Arguments**: 5 arguments (exceeding 5 requires grouping parameters into a dataclass or Pydantic schema).

### 2.3 Naming Conventions
- **Modules & Packages**: `snake_case` (`trigger_scan.py`, `anthropic_adapter.py`).
- **Classes**: `PascalCase` (`TriggerRepositoryScanUseCase`, `ReviewJob`).
- **Functions & Methods**: `snake_case` (`execute`, `list_by_job_id`).
- **Variables & Attributes**: `snake_case` (`organization_id`, `job_status`).
- **Constants**: `UPPER_SNAKE_CASE` (`MAX_RETRY_ATTEMPTS`, `DEFAULT_PAGE_SIZE`).
- **Interfaces / Protocols**: Suffix with `Port` or `RepositoryPort` (`AIProviderPort`, `ReviewJobRepositoryPort`).

### 2.4 Docstring Standard
All public modules, classes, and methods MUST include Google-style docstrings:

```python
async def execute(self, command: TriggerScanCommand) -> ReviewJobDTO:
    """Triggers an asynchronous code review job for a target repository commit.

    Args:
        command: The validated trigger command payload containing organization,
            repository, and commit SHA identifiers.

    Returns:
        ReviewJobDTO: A lightweight Data Transfer Object representing the created job.

    Raises:
        TenantAccessDeniedException: If the organization ID is not authorized.
        RepositoryNotFoundException: If the target repository ID does not exist.
    """
```

---

## 3. Frontend TypeScript & React Standards

### 3.1 Tooling & Formatting Rules
- **TypeScript Target**: Strict Mode (`"strict": true` in `tsconfig.json`). Zero implicit `any`.
- **Code Formatter**: Prettier (Print width: 100, single quotes, trailing comma: "all", semi: true).
- **Linter**: ESLint with `airbnb-typescript` base, `react-hooks/recommended`, and `@typescript-eslint/recommended`.

### 3.2 Metrics & File Size Limits
- **Maximum Component File Length**: 250 lines per `.tsx` component file.
- **Maximum Component Function Length**: 50 lines per component function. Extract sub-views or custom hooks if exceeded.
- **Maximum Hook Length**: 40 lines per custom hook.

### 3.3 Component & File Naming
- **Components**: `PascalCase.tsx` (`RepositoryCard.tsx`, `HeaderNavigation.tsx`).
- **Custom Hooks**: `camelCase.ts` starting with `use` (`useScanHistory.ts`, `useAuthSession.ts`).
- **Utilities & API Modules**: `camelCase.ts` (`apiClient.ts`, `formatters.ts`).
- **Types & Interfaces**: `PascalCase` prefixed with `T` or suffix with `Props`/`DTO` (`RepositoryDTO`, `ButtonProps`).

---

## 4. SOLID Principles Justification Matrix

Every module produced in subsequent phases MUST adhere to SOLID principles. The following justifications govern code review acceptance:

1. **Single Responsibility Principle (SRP)**: Each class or module MUST have exactly one reason to change. Use cases perform business workflow orchestration only; repositories perform database persistence only; API controllers handle HTTP request routing only.
2. **Open/Closed Principle (OCP)**: Modules MUST be open for extension but closed for modification. Adding a new linter (e.g. ESLint or Bandit) or new AI model provider is accomplished by adding a new concrete adapter class implementing `AIProviderPort`, without modifying application use cases.
3. **Liskov Substitution Principle (LSP)**: Any implementation of a domain interface MUST be completely substitutable for its abstraction. Use cases interacting with `AIProviderPort` MUST function identically whether injected with `AnthropicClaudeAdapter` or an in-memory `FakeAIProvider`.
4. **Interface Segregation Principle (ISP)**: Clients MUST NOT be forced to depend on methods they do not use. Domain ports are split into small, focused protocols (`ReviewJobRepositoryPort`, `FindingRepositoryPort`) rather than a single monolithic database interface.
5. **Dependency Inversion Principle (DIP)**: High-level application use cases MUST NOT depend on low-level infrastructure modules; both MUST depend on abstract domain ports defined in `src/app/domain/`.

---

## 5. Git Commit & Branch Naming Conventions

### 5.1 Conventional Commits Standard
Commit messages MUST follow the Conventional Commits specification:
`<type>(<scope>): <short summary in imperative mood>`

- **Allowed Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `chore`, `ci`.
- **Allowed Scopes**: `requirements`, `design`, `architecture`, `scaffold`, `auth`, `github`, `scanner`, `sast`, `ai`, `orchestrator`, `reports`, `dashboard`, `notif`, `infra`.
- **Example**: `feat(ai): implement AnthropicClaudeAdapter with structured JSON validation`

### 5.2 Branch Naming Standard
Branch names MUST follow the pattern:
`<type>/phase-<phase_number>-<short-description>`

- **Examples**:
  - `docs/phase-01-requirement-analysis`
  - `docs/phase-02-system-design`
  - `docs/phase-03-software-architecture`
  - `chore/phase-04-folder-structure`
  - `feat/phase-05-backend-setup`
