# User Personas & Use Case Specifications

## 1. Document Overview
This document defines the primary user personas and concrete use-case narratives for the **AI Code Review Platform**. It establishes target user roles, business goals, and 12 end-to-end operational use cases complete with preconditions, main execution flows, postconditions, edge cases, and requirement traceability.

---

## 2. User Personas

### Persona 1: Organization Administrator (Org Admin)
- **Name**: Alex Vance
- **Role**: VP of Engineering / Platform Lead
- **Responsibilities**: Oversees enterprise dev tools, manages GitHub App integration across 50+ engineering teams, configures security rules, enforces RBAC policies, and monitors SaaS subscription quotas.
- **Key Needs**: Seamless GitHub SSO/App installation, multi-tenant isolation, unified user management, immutable audit logging for compliance, centralized billing/quota enforcement.

### Persona 2: Team Lead / Senior Engineering Manager (Team Lead)
- **Name**: Sarah Chen
- **Role**: Engineering Lead (Backend Core Services)
- **Responsibilities**: Manages team PR velocity, ensures code review quality across 12 developers, configures team-specific static analysis rules, tracks AI recommendation accuracy.
- **Key Needs**: Fast automated PR checks (<2 min), high signal-to-noise ratio in code reviews, actionable code suggestions, custom `.reviewignore` controls, Slack alerts.

### Persona 3: Software Engineer / Developer (Developer)
- **Name**: Jordan Rivera
- **Role**: Senior Full-Stack Developer
- **Responsibilities**: Writes code, opens pull requests daily, addresses security and performance findings, reviews peer PRs.
- **Key Needs**: Immediate PR feedback in GitHub UI, clear line-by-line AI explanations with replacement diffs, easy ability to accept or flag false positives without leaving GitHub.

### Persona 4: Security Auditor & Compliance Officer (Security Auditor)
- **Name**: Marcus Thorne
- **Role**: Principal Security & Compliance Analyst
- **Responsibilities**: Conducts quarterly SOC 2 and ISO 27001 compliance reviews, audits SAST/AI vulnerability detection coverage, enforces PII protection under GDPR.
- **Key Needs**: Exportable JSON/Markdown audit reports, zero-plaintext secret compliance, strict tenant isolation, immutable audit logs of all configuration changes.

---

## 3. Concrete Use Case Specifications

### UC-01: Installing the GitHub App & Configuring Tenant Organization
- **Actor**: Org Admin (Alex Vance)
- **Preconditions**:
  1. Alex is authenticated into the AI Code Review Platform via GitHub OAuth (FR-002).
  2. Alex possesses Organization Owner permissions on target GitHub organization `AcmeCorp`.
- **Main Execution Flow**:
  1. Alex navigates to Platform Admin Settings -> Organization Setup.
  2. Alex clicks "Connect GitHub Organization" and is redirected to GitHub App Installation screen.
  3. Alex selects target organization `AcmeCorp` and approves requested permission scopes (FR-004, NFR-006).
  4. GitHub redirects back with `installation_id`. The platform provisions an `Organization` record mapped to the installation ID (FR-001).
  5. The platform registers GitHub webhook subscriptions for `pull_request`, `push`, and `installation` events (FR-005).
- **Postconditions**:
  1. GitHub App is active; repositories are discovered and ready for synchronization (FR-007).
  2. Audit log entry is generated recording the installation (NFR-014).
- **Edge Cases**:
  - *Restricted Installation*: If Admin installs App on selected repos only, system marks unselected repos as "Not Authorized".
- **Traceability**: FR-001, FR-002, FR-004, FR-005, NFR-006, NFR-014

---

### UC-02: Automatic Pull Request Code Review Execution
- **Actor**: Developer (Jordan Rivera)
- **Preconditions**:
  1. Target repository `AcmeCorp/payment-service` is connected to the platform.
  2. Developer opens a Pull Request on GitHub.
- **Main Execution Flow**:
  1. GitHub triggers a `pull_request.opened` webhook event sent to `/api/v1/webhooks/github` (FR-005).
  2. The webhook receiver verifies the HMAC-SHA256 signature (FR-005, NFR-004) and enqueues a review job in Redis.
  3. The platform posts a `queued` Check Run to GitHub PR (FR-006).
  4. Worker claims the job, extracts git diff for modified files (FR-009), runs language linters (Ruff, Bandit) concurrently (FR-011), and invokes the AI Review Engine via `AIProviderPort` (FR-014, FR-015).
  5. Findings are canonicalized, deduplicated (FR-012, FR-017), and assembled into Markdown and JSON reports (FR-018).
  6. The platform updates GitHub Check Run to `success` with inline PR comments attached to specific file lines (FR-006).
- **Postconditions**:
  1. PR display shows inline automated code review comments with suggested diff replacements.
  2. Review job state reaches `completed` in PostgreSQL.
- **Edge Cases**:
  - *Large PR (>100 files)*: System applies `.reviewignore` filters automatically; diffs are chunked by module (FR-008, FR-015).
- **Traceability**: FR-005, FR-006, FR-009, FR-011, FR-012, FR-014, FR-015, FR-017, FR-018, NFR-003

---

### UC-03: On-Demand Full Repository Security & Quality Scan
- **Actor**: Team Lead (Sarah Chen)
- **Preconditions**:
  1. Repository `AcmeCorp/legacy-monolith` is connected.
  2. Sarah holds `Reviewer` or `Admin` role.
- **Main Execution Flow**:
  1. Sarah logs into platform Web UI, selects `legacy-monolith`, and clicks "Trigger Full Scan".
  2. System classifies repository size tier (Medium Tier, 85k LOC) (FR-008).
  3. Celery worker initiates shallow git clone (`--depth 1`) in a sandboxed execution container (FR-010).
  4. Multi-linter static analysis (Semgrep, Bandit, ESLint) and AI review run across source tree (FR-011, FR-014).
  5. Findings are aggregated and saved to PostgreSQL (FR-017).
  6. Web UI displays scan status progressing from `cloning -> static_analysis -> ai_review -> report_ready -> completed`.
- **Postconditions**:
  1. Complete repository health report is available on the dashboard (FR-018, FR-019).
  2. Transient sandbox directory is completely purged from disk.
- **Edge Cases**:
  - *Scan Timeout*: If full scan exceeds size SLA (15 min for Medium tier), worker cancels execution gracefully and logs partial findings.
- **Traceability**: FR-008, FR-010, FR-011, FR-014, FR-017, FR-018, FR-019, NFR-003

---

### UC-04: Reviewing AI Code Suggestions & Applying Feedback
- **Actor**: Developer (Jordan Rivera)
- **Preconditions**:
  1. Review job has completed on Jordan's PR with 3 AI findings.
- **Main Execution Flow**:
  1. Jordan views inline PR review comments on GitHub.
  2. Jordan reviews an AI suggestion highlighting an unhandled async exception in `payment_gateway.py:line 142`.
  3. Jordan clicks "Apply Suggestion" directly inside GitHub interface or copies suggested diff code snippet.
  4. Alternatively, if Jordan disagrees with the AI finding, Jordan reacts with a thumbs-down or resolves the comment as "False Positive".
  5. Platform webhook receiver captures the comment reaction/resolution event and updates agreement metrics in database (FR-020).
- **Postconditions**:
  1. AI model accuracy metrics update on Team Lead dashboard (FR-020).
- **Edge Cases**:
  - *Modified Lines*: If developer modifies lines, subsequent PR push triggers incremental diff re-scan (FR-009).
- **Traceability**: FR-009, FR-016, FR-020

---

### UC-05: Configuring Custom Static Analysis & AI Review Rulesets
- **Actor**: Team Lead (Sarah Chen)
- **Preconditions**:
  1. Sarah has `Reviewer` or `Admin` privileges in Organization `AcmeCorp`.
- **Main Execution Flow**:
  1. Sarah navigates to Team Settings -> Code Review Rulesets.
  2. Sarah enables mandatory rule "Strict SQL Injection Inspection" and sets minimum AI confidence threshold to `0.80`.
  3. Sarah defines custom path exclusion pattern (`vendor/**`, `tests/fixtures/**`) stored in database and syncs `.reviewignore` file.
  4. Sarah clicks "Save Ruleset Config".
- **Postconditions**:
  1. Future PR scans for team repositories immediately apply updated ruleset and confidence threshold.
  2. Change event is logged in immutable audit log (NFR-014).
- **Traceability**: FR-008, FR-011, FR-014, FR-022, NFR-014

---

### UC-06: Monitoring Code Quality Trends & AI Agreement Metrics
- **Actor**: Team Lead (Sarah Chen) / Org Admin (Alex Vance)
- **Preconditions**:
  1. Platform has accumulated real scan history over prior 30 days.
- **Main Execution Flow**:
  1. User opens Platform Dashboard -> Analytics Overview.
  2. UI issues REST query `GET /api/v1/analytics/trends?timeframe=30d` (FR-019).
  3. Backend executes aggregated database query calculating mean scan duration, vulnerability density by severity, and AI acceptance rate (FR-019, FR-020).
  4. Recharts frontend renders line graphs showing security trend decrease and bar charts showing team AI agreement (FR-019, FR-020).
- **Postconditions**:
  1. User inspects real performance trends. No mock data is rendered; empty state components display if data range is sparse (NFR-001).
- **Traceability**: FR-019, FR-020, NFR-001, NFR-002

---

### UC-07: Generating & Exporting Security Audit Compliance Reports
- **Actor**: Security Auditor (Marcus Thorne)
- **Preconditions**:
  1. Marcus holds `Security Auditor` or `Viewer` permissions.
- **Main Execution Flow**:
  1. Marcus navigates to Compliance -> Audit Reports.
  2. Marcus selects report scope ("All Repositories, Q3 Security Audit") and output format (JSON / Markdown / PDF).
  3. System queries all `CRITICAL` and `HIGH` severity findings across repositories, combining static analysis and AI verification records (FR-018).
  4. System builds machine-readable JSON compliance export conforming to `/api/v1/schemas/review-report.json`.
  5. Marcus downloads report bundle.
- **Postconditions**:
  1. Report download event is logged in audit log (NFR-014).
- **Traceability**: FR-018, FR-022, NFR-014

---

### UC-08: Managing Role-Based Access Control & Team Assignments
- **Actor**: Org Admin (Alex Vance)
- **Preconditions**:
  1. Alex is logged in as `Admin`.
- **Main Execution Flow**:
  1. Alex opens Admin Console -> User & Role Management.
  2. Alex invites new team member `sarah@acmecorp.com` and assigns role `Reviewer` (FR-022).
  3. Alex updates existing developer Jordan from `Developer` to `Reviewer` role for team `Backend Services`.
  4. System validates admin authorization and updates RBAC permission assignments in PostgreSQL (FR-022).
- **Postconditions**:
  1. Jordan receives elevated permissions to adjust review rulesets and initiate full scans (FR-022).
- **Traceability**: FR-001, FR-022, NFR-014

---

### UC-09: Handling Monorepo Diff Scans with File Exclusions
- **Actor**: Developer (Jordan Rivera)
- **Preconditions**:
  1. Monorepo `AcmeCorp/mega-app` contains >600,000 LOC across 15 sub-packages.
- **Main Execution Flow**:
  1. Jordan submits a PR modifying 4 files inside `services/checkout/`.
  2. Inbound webhook identifies `mega-app` as `Monorepo` tier (FR-008).
  3. Scanning engine extracts modified file path list, filtering out generated protobuf files and vendor packages (FR-009).
  4. Static analysis and AI prompt builder scope context exclusively to `services/checkout/` modified lines (FR-009, FR-015).
  5. Review completes within 3.5 minutes (well under 30 min Monorepo SLA) (NFR-003).
- **Postconditions**:
  1. Targeted inline review is posted to GitHub PR without scanning unchanged sub-packages.
- **Traceability**: FR-008, FR-009, FR-011, FR-015, NFR-003

---

### UC-10: Receiving & Responding to Real-Time Slack Security Alerts
- **Actor**: Team Lead (Sarah Chen)
- **Preconditions**:
  1. Team `Backend Services` has configured Slack Webhook channel `#alerts-backend-security` (FR-021).
- **Main Execution Flow**:
  1. Automatic PR review detects a `CRITICAL` hardcoded JWT private key in `auth_controller.py`.
  2. Notification service detects `CRITICAL` severity severity and dispatches high-priority Slack webhook payload (FR-021).
  3. Sarah receives instant notification in Slack containing repository name, PR link, file path, line number, and vulnerability description.
  4. Sarah clicks PR link directly from Slack to block PR merge.
- **Postconditions**:
  1. Critical security risk is intercepted prior to deployment.
- **Traceability**: FR-012, FR-018, FR-021

---

### UC-11: Retrying Incomplete Scans & Managing API Rate Limit Cooldowns
- **Actor**: System / Celery Worker
- **Preconditions**:
  1. Anthropic API experiences transient HTTP 429 Rate Limit error during AI review phase.
- **Main Execution Flow**:
  1. AI review engine catches HTTP 429 error via `AIProviderPort` adapter (FR-014).
  2. Resilience circuit breaker intercepts failure, calculates exponential backoff delay with full jitter (NFR-012), and re-enqueues job attempt to Redis.
  3. Worker pauses Anthropic calls for 30-second cooldown window.
  4. Job retries attempt 2 successfully, completing report generation (FR-016).
- **Postconditions**:
  1. Scan completes successfully despite external provider outage.
- **Traceability**: FR-014, FR-016, NFR-012

---

### UC-12: Processing GDPR Data Deletion & PII Removal Requests
- **Actor**: Security Auditor (Marcus Thorne) / Org Admin (Alex Vance)
- **Preconditions**:
  1. Former developer requests removal of personal data under GDPR.
- **Main Execution Flow**:
  1. Admin opens Admin Settings -> Privacy & GDPR Compliance.
  2. Admin enters target developer user ID / author email.
  3. System initiates PII purging service: author email fields in historical scan records are scrubbed/anonymized, and cached code diff snippets are hard-deleted (NFR-008).
- **Postconditions**:
  1. System confirms zero PII retained for target user while preserving aggregate historical security metrics.
- **Traceability**: NFR-008, NFR-014
