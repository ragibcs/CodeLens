# Canonical System Glossary

## 1. Overview
This glossary establishes unambiguous, standardized domain terminology for the **AI Code Review Platform**. All requirements, architecture documentation, API schemas, and code implementations MUST adhere to these exact definitions.

---

## 2. Core Domain Concepts

### Finding
An individual issue, security flaw, performance bottleneck, or code quality defect identified during a code scan by either a static analysis tool (linter/SAST) or the AI Review Engine. A `Finding` is uniquely identified, pinned to a commit SHA, file path, line number range, and assigned a canonical `Severity`.

### Review Job
An asynchronous processing task spawned in response to a GitHub event (PR open/update) or manual user trigger. A `Review Job` transitions through a deterministic state machine (`queued -> cloning -> static_analysis -> ai_review -> aggregating -> report_ready -> notified -> completed | failed`) to produce a `Review Report`.

### Severity
The standardized criticality classification assigned to a `Finding`. The platform defines five immutable severity tiers:
1. `CRITICAL`: Immediate security vulnerability (e.g., credential leak, SQL injection, remote code execution) requiring merge block.
2. `HIGH`: Severe vulnerability or severe bug (e.g., unhandled exception, resource leak) strongly recommended to block merge.
3. `MEDIUM`: Moderate issue (e.g., missing validation, performance antipattern, deprecated API usage).
4. `LOW`: Code quality or maintenance issue (e.g., minor style deviation, redundant logic).
5. `INFO`: Informational suggestion or documentation improvement.

### Rule Set
A configurable collection of static analysis rules, linter flags, and AI prompt instructions assigned to a Team or Repository. Rule Sets govern which linters execute, severity threshold overrides, file path exclusion patterns (`.reviewignore`), and minimum AI confidence score requirements.

### Organization
The top-level tenant entity representing a company, enterprise, or GitHub Organization. An `Organization` acts as the root boundary for multi-tenant data isolation, GitHub App installation, subscription quotas, and billing.

### Team
A organizational subgroup belonging exclusively to a single parent `Organization`. `Teams` group repositories and developers together for permission scoping, custom Rule Sets, and team-level metrics aggregation.

### Repository
A source code repository synchronized from GitHub under an `Organization` or `Team`. Repositories store language metadata, default branch configurations, scan histories, and size tier classifications.

### Size Tier
A metric-driven categorization of a Repository based on Lines of Code (LOC) and file count, dictating processing SLAs and concurrency limits:
- `Small Tier`: <10,000 LOC
- `Medium Tier`: 10,000 - 100,000 LOC
- `Large Tier`: 100,000 - 500,000 LOC
- `Monorepo Tier`: >500,000 LOC

---

## 3. Technical & Integration Terminology

### Static Analysis
Deterministic, rule-based code inspection conducted without executing the program. Performed using open-source tools (Ruff, Bandit, Semgrep, ESLint) to detect syntax errors, security vulnerabilities, and lint violations.

### AI Review Engine
The non-deterministic reasoning layer responsible for context-aware code review. Leverages Large Language Models via `AIProviderPort` to analyze complex logic, cross-file context, performance implications, and generate inline code replacement diffs.

### AIProviderPort
The abstract Python port/interface (`AIProviderPort`) defined in the domain layer that decouples application logic from specific LLM vendors. Enables zero-code-change switching between Anthropic Claude API, OpenAI, or self-hosted models.

### Deduplication
The aggregation algorithm that merges overlapping `Findings` reported on identical file/line coordinates by both static analysis tools and the AI Review Engine into a single unified finding.

### Check Run
A GitHub Checks API entity created on a target PR commit SHA that reflects real-time scan progress (`queued`, `in_progress`, `completed`) and displays the markdown summary report inside GitHub.

### Webhook HMAC
The Hash-based Message Authentication Code (HMAC-SHA256) signature delivered in the `X-Hub-Signature-256` HTTP header of GitHub webhooks, used to cryptographically verify payload authenticity before processing.

### Audit Log
An immutable, append-only record (`audit_logs`) tracking administrative, security, and access events (logins, role changes, rule edits, data exports) for SOC 2 Type II compliance.

### Agreement Rate
The percentage metric calculated by dividing accepted AI code review suggestions by the total number of AI suggestions evaluated by human developers (`Accepted / (Accepted + Rejected)`).

### Definition of Ready (DoR)
A checklist of prerequisite criteria (schema definition, interface contract, test cases) that must be satisfied before a functional requirement can be implemented by engineering teams in downstream phases.

### Clean Architecture
The software design methodology separating software into concentric layers (`Interface -> Application -> Domain <- Infrastructure`) with an immutable inward dependency rule, ensuring domain logic remains decoupled from frameworks and external services.
