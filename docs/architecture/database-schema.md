# Database Schema Specification & Entity Relationship Diagram

## 1. Executive Summary & ER Diagram

This document defines the relational database schema, index design, foreign key cascading semantics, and migration guidelines for the **AI Code Review Platform** PostgreSQL 16 database.

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ ORGANIZATION_MEMBERS : contains
    ORGANIZATIONS ||--o{ REPOSITORIES : owns
    ORGANIZATIONS ||--o{ REVIEW_JOBS : executes
    ORGANIZATIONS ||--o{ RULE_SETS : configures
    ORGANIZATIONS ||--o{ FINDINGS : isolates
    ORGANIZATIONS ||--o{ NOTIFICATIONS : routes
    ORGANIZATIONS ||--o{ AUDIT_LOGS : records

    USERS ||--o{ ORGANIZATION_MEMBERS : belongs_to
    USERS ||--o{ AUDIT_LOGS : triggers

    REPOSITORIES ||--o{ REVIEW_JOBS : contains
    REPOSITORIES ||--o{ NOTIFICATIONS : generates

    REVIEW_JOBS ||--o{ FINDINGS : produces
    REVIEW_JOBS ||--o{ NOTIFICATIONS : dispatches

    RULE_SETS ||--o{ RULES : contains
    RULES ||--o{ FINDINGS : triggers

    ORGANIZATIONS {
        uuid id PK
        string name
        string slug UK
        bigint github_installation_id
        timestamp created_at
        timestamp updated_at
    }

    USERS {
        uuid id PK
        bigint github_user_id UK
        string username
        string email
        string avatar_url
        boolean is_active
        timestamp created_at
        timestamp updated_at
    }

    ORGANIZATION_MEMBERS {
        uuid id PK
        uuid organization_id FK
        uuid user_id FK
        enum role
        timestamp created_at
        timestamp updated_at
    }

    REPOSITORIES {
        uuid id PK
        uuid organization_id FK
        bigint github_repo_id UK
        string name
        string full_name
        string default_branch
        boolean is_private
        enum size_tier
        integer lines_of_code
        integer file_count
        timestamp created_at
        timestamp updated_at
    }

    REVIEW_JOBS {
        uuid id PK
        uuid organization_id FK
        uuid repository_id FK
        enum status
        enum trigger_type
        string commit_sha
        integer pr_number
        timestamp queued_at
        timestamp started_at
        timestamp completed_at
        text error_message
        timestamp created_at
        timestamp updated_at
    }

    RULE_SETS {
        uuid id PK
        uuid organization_id FK
        string name
        text description
        boolean is_default
        timestamp created_at
        timestamp updated_at
    }

    RULES {
        uuid id PK
        uuid rule_set_id FK
        string code
        string name
        string tool
        enum severity
        boolean is_enabled
        text custom_prompt_instructions
        timestamp created_at
        timestamp updated_at
    }

    FINDINGS {
        uuid id PK
        uuid organization_id FK
        uuid review_job_id FK
        uuid rule_id FK
        enum source
        enum severity
        enum status
        string file_path
        integer line_start
        integer line_end
        text message
        text suggested_fix
        float confidence_score
        timestamp created_at
        timestamp updated_at
    }

    NOTIFICATIONS {
        uuid id PK
        uuid organization_id FK
        uuid repository_id FK
        uuid review_job_id FK
        enum channel
        enum status
        string target_address
        text payload
        text error_log
        timestamp created_at
        timestamp updated_at
    }

    AUDIT_LOGS {
        uuid id PK
        uuid organization_id FK
        uuid actor_user_id FK
        string action
        string target_type
        string target_id
        string ip_address
        string user_agent
        text metadata_json
        timestamp created_at
        timestamp updated_at
    }
```

---

## 2. Table-by-Table Specifications & Indexing Rationale

### 2.1 `organizations`
- **Purpose**: Top-level tenant root for multi-tenant isolation.
- **Indexes**:
  - `slug`: Unique index for fast URL tenant resolution.
  - `github_installation_id`: Index for looking up tenant organization by inbound GitHub App webhook payload.

### 2.2 `repositories`
- **Purpose**: Stores GitHub repositories synchronized under an organization.
- **Foreign Keys**: `organization_id -> organizations.id` (`ON DELETE RESTRICT` — prevents accidental organization deletion while active repositories exist).
- **Indexes**:
  - `github_repo_id`: Unique index for webhook repository mapping.
  - Composite Index `(organization_id, created_at)`: Optimizes tenant repository list queries.

### 2.3 `review_jobs`
- **Purpose**: Asynchronous code review execution records driving the state machine (`QUEUED -> COMPLETED | FAILED`).
- **Foreign Keys**: `organization_id` (`ON DELETE CASCADE`), `repository_id` (`ON DELETE CASCADE`).
- **Indexes**:
  - Composite Index `(organization_id, status)`: Optimizes worker queue picking and active tenant concurrency monitoring (`NFR-009`).
  - Composite Index `(repository_id, created_at)`: Optimizes scan history listing for a repository.

### 2.4 `findings`
- **Purpose**: Canonical defects identified by static analysis and AI reasoning.
- **Foreign Keys**: `organization_id` (`ON DELETE CASCADE`), `review_job_id` (`ON DELETE CASCADE`), `rule_id` (`ON DELETE SET NULL`).
- **Indexes**:
  - Composite Index `(review_job_id, severity)`: Dominant Query Pattern 1 ("Fetch all findings for a specific review job sorted by severity").
  - Composite Index `(organization_id, status, severity)`: Dominant Query Pattern 2 ("Fetch all open critical/high vulnerabilities for an organization over time for analytics dashboards").
  - Composite Index `(file_path, line_start)`: Optimizes PR diff line matching and deduplication checks (`FR-017`).

### 2.5 `audit_logs`
- **Purpose**: Append-only immutable log of administrative actions for SOC 2 Type II compliance (`NFR-014`).
- **Indexes**:
  - Composite Index `(organization_id, created_at)`: Optimizes tenant audit log compliance exports (`FR-018`).

---

## 3. Safe Enum Migration Guidance

Database Enums (`OrganizationRole`, `JobStatus`, `Severity`, `FindingSource`, `FindingStatus`, `SizeTier`) are stored as string-mapped Python `enum.Enum` types (`SQLEnum(native_enum=False)`).

### Safe Pattern for Adding Enum Values in Future Migrations:
1. Always append new values to the end of the Python Enum definition. Never remove or reorder existing values.
2. In Alembic migrations, update the Check Constraint using `op.create_check_constraint` or `op.alter_column` without dropping historical rows.
3. Deprecated Enum values MUST remain in code marked `# DEPRECATED` to ensure historic scan records remain queryable.
