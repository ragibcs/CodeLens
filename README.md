# AI Code Review Platform (CodeLens)

An enterprise-grade, event-driven AI Code Review Platform that connects to GitHub, performs static analysis (Ruff, Bandit, Semgrep, ESLint), runs context-aware AI code reviews via the Anthropic Claude API, and surfaces actionable findings through interactive dashboards, PR inline comments, and multi-channel notifications.

---

## Architecture Overview

The system is built as a monorepo following **Clean Architecture (Hexagonal Architecture / Ports & Adapters)** principles:

- **Backend**: Python 3.12+, FastAPI, SQLAlchemy 2.0 (async), Alembic, Pydantic v2, Celery 5, Redis 7, PostgreSQL 16.
- **Frontend**: React 18, TypeScript (Strict Mode), Vite, TanStack Query v5, Zustand, TailwindCSS, Recharts.
- **AI Layer**: Anthropic Claude API via an abstract `AIProviderPort` interface.

For full architectural specifications, layering rules, and design patterns, see:
- [Backend Software Architecture Documentation](docs/architecture/software-architecture.md)
- [Frontend Software Architecture Documentation](docs/architecture/frontend-architecture.md)
- [Architecture Decision Records (ADRs)](docs/architecture/adr/)
- [System Design Specification](docs/design/system-design.md)
- [Functional Requirements](docs/requirements/functional-requirements.md)

---

## Prerequisites

Ensure the following tooling is installed on your local development machine:

- **Python**: 3.12 or higher
- **Poetry**: 1.8.0 or higher
- **Node.js**: 20.0.0 or higher (Required for ESLint static analysis engine)
- **npm**: 10.0.0 or higher
- **Static Analysis Tools**: `ruff`, `bandit`, `semgrep` (Python) and `eslint` (Node.js)
- **Docker & Docker Compose**: For local PostgreSQL, Redis, and MinIO service dependencies
- **git** and **pre-commit**

---

## Quickstart & Local Setup

### 1. Clone Repository & Setup Environment
```bash
git clone https://github.com/ragibcs/CodeLens.git
cd CodeLens

# Copy example environment variables
cp .env.example .env
```

### 2. Backend Setup & Local Server Run
```bash
cd backend

# Install Python dependencies via Poetry
poetry install

# Run backend linters & type checker
poetry run ruff check .
poetry run mypy src

# Run backend development server (Uvicorn)
poetry run uvicorn app.interface.api.main:app --reload
```

### 3. Frontend Setup
```bash
cd ../frontend

# Install Node modules
npm install

# Run frontend linters & type checker
npm run lint
npm run typecheck
```

### 4. Git Pre-Commit Hooks Setup
```bash
cd ..
pre-commit install
```

---

## Running Quality & Test Suites

### Backend Quality Commands
```bash
cd backend

# Code formatting & linting
poetry run black --check .
poetry run isort --check .
poetry run ruff check .
poetry run mypy src

# Architecture dependency direction linting
poetry run lint-imports

# Unit & Integration tests
poetry run pytest
```

### Frontend Quality Commands
```bash
cd frontend

# Code linting & formatting check
npm run lint
npm run format:check

# TypeScript type checking
npm run typecheck

# Unit tests
npm run test
```

---

## License

Enterprise Proprietary — All Rights Reserved.
