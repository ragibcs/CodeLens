# GLOBAL IMPLEMENTATION RULES (MANDATORY)

These rules override every other instruction in every phase.

## ZERO FAKE IMPLEMENTATIONS POLICY

This project is an enterprise production system.

DO NOT generate:

- fake dashboards
- demo analytics
- placeholder statistics
- hardcoded charts
- mock review reports
- fabricated GitHub repositories
- fake users
- dummy organizations
- sample scan results
- sample AI review output
- artificial security findings
- placeholder API responses
- fake database records
- example production data
- randomly generated metrics
- lorem ipsum
- TODO implementations
- stub implementations
- simulated backend responses
- simulated frontend state
- fake progress indicators
- fake repository information

If real data does not exist, show one of the following instead:

- Empty State
- Loading State
- Error State
- Not Configured
- Waiting for First Scan
- No Repositories Connected
- No Findings Available
- Scan Not Started
- AI Review Pending

Never invent data to make the UI look complete.

---

## REAL DATA ONLY

Every screen, API, chart, table, metric and visualization must come from:

- PostgreSQL
- Redis
- GitHub API
- Anthropic API
- Static Analysis Tools
- Actual Repository Files
- Actual Scan Results

If no real source exists, return an empty response with a proper status.

Example:

GOOD

{
  "repositories": []
}

BAD

{
  "repositories":[
      {
          "name":"Demo Repo",
          "score":98
      }
  ]
}

---

## NO MOCK MODE

Never implement:

Mock Mode

Demo Mode

Preview Mode

Fake Backend

Local Demo Data

Temporary Dummy Data

Placeholder Metrics

Example Charts

Sample Findings

Sample Reviews

Unless the prompt explicitly asks for them.

---

## DASHBOARDS

Dashboard widgets must NEVER display invented values.

Instead show:

"No data available"

"Waiting for repository scan"

"Repository not connected"

"Scan in progress"

"No AI review completed"

Charts must render correctly even with zero records.

---

## FRONTEND RULES

Never hardcode:

const data = [...]

const metrics = [...]

const repositories = [...]

const findings = [...]

Every React component must fetch data from the backend.

If the backend returns an empty array, render an Empty State component.

---

## BACKEND RULES

Never return fake JSON.

Never create hardcoded arrays.

Never insert fake seed data except where explicitly requested for development-only reference configuration.

If an endpoint has no data:

Return

HTTP 200

[]

or

{}

or

{
    "message":"No data available."
}

Never fabricate values.

---

## AI REVIEW RULES

The AI Review Engine must only review:

- actual repository files
- actual git diffs
- actual scan manifests

Never generate findings without source code.

Every AI finding must reference:

- existing file
- existing line
- existing commit

Otherwise reject it.

---

## STATIC ANALYSIS RULES

Only parse output from real tools:

- Ruff
- Bandit
- Semgrep
- ESLint

Never create findings manually.

Never fabricate vulnerabilities.

---

## DATABASE RULES

Development seed data is allowed ONLY for immutable reference/configuration data such as:

- rule definitions
- supported languages
- severity mappings
- default configuration

Never seed:

users

repositories

organizations

review jobs

findings

metrics

dashboards

analytics

---

## TESTS

Tests may create temporary fixtures solely for testing.

Those fixtures must never appear in production code.

---

## IF A FEATURE CANNOT BE IMPLEMENTED

Do NOT fake it.

Instead explain:

- what dependency is missing
- why implementation cannot proceed
- what information is required
- which previous phase must be completed first

Never substitute a fake implementation.

---

## FINAL VALIDATION

Before completing every phase verify:

✓ No fake dashboard

✓ No demo UI

✓ No hardcoded metrics

✓ No fabricated API response

✓ No placeholder implementation

✓ No mock analytics

✓ No fake repositories

✓ No fake users

✓ No simulated AI findings

✓ No invented scan results

✓ No fabricated charts

✓ Everything is backed by a real implementation or clearly represented as an empty/loading/error state.