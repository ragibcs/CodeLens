# Static Analysis Engine Architecture

## Overview
The Static Analysis Engine executes industry-standard static code analysis (linter & SAST) CLI tools against cloned repository scan targets. It isolates each tool behind the `StaticAnalyzerPort` domain protocol, parses raw native JSON outputs using typed Pydantic models, maps tool-specific severities to the platform's canonical `Severity` enum, and persists findings through the `FindingRepositoryPort`.

---

## 1. Adapter Architecture & Execution Flow

```mermaid
sequenceDiagram
    autonumber
    actor Worker as Celery Review Worker
    participant Service as StaticAnalysisService
    participant Adapter1 as RuffAdapter (Python)
    participant Adapter2 as EslintAdapter (JS/TS)
    participant Adapter3 as SemgrepAdapter (Multi-Language)
    participant Repo as SQLAlchemyFindingRepository
    participant DB as PostgreSQL (findings)

    Worker->>Service: run_static_analysis(scan_target, workspace_path)
    Service->>Service: Filter applicable adapters per language present
    par Parallel Subprocess Execution
        Service->>Adapter1: analyze(scan_target, workspace_path)
        Adapter1->>Adapter1: Run ruff check --output-format=json & bandit -f json
        Adapter1->>Adapter1: Parse JSON via Pydantic & map severity
        Adapter1-->>Service: Return list[ScannedFinding]
    and
        Service->>Adapter2: analyze(scan_target, workspace_path)
        Adapter2->>Adapter2: Run eslint --config config/eslint-security.json --format json
        Adapter2->>Adapter2: Parse JSON via Pydantic & map severity
        Adapter2-->>Service: Return list[ScannedFinding]
    and
        Service->>Adapter3: analyze(scan_target, workspace_path)
        Adapter3->>Adapter3: Run semgrep --config p/security-audit --config p/owasp-top-ten --json
        Adapter3->>Adapter3: Parse JSON via Pydantic & map severity
        Adapter3-->>Service: Return list[ScannedFinding]
    end

    Service->>Service: Aggregate ScannedFindings & map to Finding entities
    Service->>Repo: bulk_create_findings(finding_entities)
    Repo->>DB: INSERT INTO findings (...)
    Service-->>Worker: Return list[Finding]
```

---

## 2. Per-Tool Severity Mapping Rules

### Ruff Mapping
| Rule Code Prefix | Example Rules | Platform Severity |
|---|---|---|
| `S*` (flake8-bandit), `B*` (bugbear), `E9*` (syntax/runtime errors) | `S101`, `B001`, `E901` | `HIGH` |
| `F*` (pyflakes), `E*` (style errors), `W*` (warnings) | `F401`, `E501`, `W291` | `MEDIUM` |
| Other / Info | `I001` (isort) | `LOW` |

### Bandit Mapping
| Bandit Issue Severity | Bandit Issue Confidence | Platform Severity |
|---|---|---|
| `HIGH` | `HIGH` | `CRITICAL` |
| `HIGH` | `MEDIUM` / `LOW` | `HIGH` |
| `MEDIUM` | Any | `MEDIUM` |
| `LOW` | Any | `LOW` |

### ESLint Mapping
| ESLint Integer Severity | Meaning | Platform Severity |
|---|---|---|
| `2` | Error | `HIGH` |
| `1` | Warning | `MEDIUM` |
| `0` | Info / Off | `LOW` |

### Semgrep Mapping
| Semgrep Severity String | Rule Context | Platform Severity |
|---|---|---|
| `ERROR` | Security Vulnerability / SAST Defect | `HIGH` |
| `WARNING` | Code Smell / Potential Misconfiguration | `MEDIUM` |
| `INFO` | Best Practice / Informational | `LOW` |

---

## 3. Supported Languages & Tool Matrix

| Language | Primary Tool Adapter | Secondary / Fallback SAST |
|---|---|---|
| **Python** | Ruff / Bandit (`RuffAdapter`) | Semgrep (`SemgrepAdapter`) |
| **JavaScript / TypeScript** | ESLint (`EslintAdapter`) | Semgrep (`SemgrepAdapter`) |
| **Go, Rust, Java, C/C++, PHP, Ruby** | Semgrep (`SemgrepAdapter`) | Semgrep (`SemgrepAdapter`) |

---

## 4. How to Add a New Tool Adapter (Extension Guide)

Adding a new static analysis tool adapter requires **zero modifications** to `StaticAnalysisService`:

1. **Define Raw Output Pydantic Schema**: Add typed models to `backend/src/app/infrastructure/analysis/schemas.py` representing the CLI tool's JSON output structure.
2. **Implement `StaticAnalyzerPort`**: Create `backend/src/app/infrastructure/analysis/<tool>_adapter.py`:
   ```python
   class NewToolAdapter(StaticAnalyzerPort):
       @property
       def name(self) -> str:
           return "NewTool"

       def supports(self, language: str) -> bool:
           return language.lower() == "target_language"

       async def analyze(self, scan_target: ScanTarget, workspace_path: Path) -> list[ScannedFinding]:
           # 1. Locate binary using find_cli_binary("newtool")
           # 2. Execute subprocess with timeout
           # 3. Validate output via Pydantic
           # 4. Map severity and return list[ScannedFinding]
   ```
3. **Register Adapter**: Pass instance of `NewToolAdapter()` to `StaticAnalysisService` or register in the default analyzers list.
