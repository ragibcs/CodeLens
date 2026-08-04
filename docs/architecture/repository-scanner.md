# Repository Scanner Architecture

## Overview
The Repository Scanner module is responsible for cloning and fetching repository source code into isolated temporary workspaces, detecting changed files (for PR diff reviews) or enumerating all files (for full repository scans), performing programming language detection, enforcing security and size guardrails, and generating a normalized JSON `ScanTarget` manifest.

---

## 1. Workspace Lifecycle Sequence Flow

```mermaid
sequenceDiagram
    autonumber
    actor Worker as Celery Review Worker
    participant Service as ScanService
    participant Fetcher as GitRepositoryFetcher
    participant Detector as LanguageDetector
    participant Disk as Local Temp Workspace (/tmp/scans/{job_id})
    participant DB as PostgreSQL (scan_manifests)

    Worker->>Service: prepare_scan_target(job_id, installation_token, clone_url)
    Service->>Fetcher: clone_or_update(token, clone_url, commit_sha, job_id)
    Fetcher->>Disk: Mkdir(mode=0o700, /tmp/scans/{job_id})
    Fetcher->>Disk: Shallow Git Clone (--depth=1 --no-single-branch)
    Fetcher->>Fetcher: Verify workspace size <= SCAN_MAX_REPO_SIZE_MB
    alt Size Exceeds Limit
        Fetcher->>Disk: Cleanup workspace (shutil.rmtree)
        Fetcher-->>Service: Raise RepositoryTooLargeError
    else Size Valid
        Fetcher-->>Service: Return workspace_path
        alt Scan Type: PR_DIFF
            Service->>Fetcher: get_changed_files(workspace, base_sha, head_sha)
            Fetcher-->>Service: Return (changed_file_paths, hunks_map)
        else Scan Type: FULL_REPOSITORY
            Service->>Fetcher: list_all_files(workspace)
            Fetcher-->>Service: Return all_tracked_file_paths
        end

        loop For Each Selected File
            Service->>Fetcher: read_file(workspace, rel_path, max_bytes)
            Fetcher-->>Service: Return file_content (or skip if binary/oversized)
            Service->>Detector: detect_language(rel_path, content)
            Detector-->>Service: Return detected_language
            Service->>Service: Build ScannedFile object & aggregate totals
        end

        Service->>DB: Persist ScanManifest(manifest_data=ScanTarget.to_dict())
        Service->>Fetcher: cleanup_workspace(workspace_path)
        Fetcher->>Disk: Securely delete directory
        Service-->>Worker: Return normalized ScanTarget manifest
    end
```

---

## 2. Configurable Scanner Guardrail Limits

Guardrail parameters are driven entirely by `Settings` (environment variables) to prevent hanging, memory exhaustion, or disk bloat:

| Configuration Setting | Default Value | Description |
|---|---|---|
| `SCAN_WORKSPACE_BASE_DIR` | `/tmp/scans` | Root directory for per-job isolated temporary workspaces. |
| `SCAN_MAX_REPO_SIZE_MB` | `500` (MB) | Maximum total disk size allowed per cloned workspace. |
| `SCAN_MAX_FILE_COUNT` | `10,000` | Maximum total target files allowed in a single scan. |
| `SCAN_MAX_FILE_SIZE_BYTES` | `1,048,576` (1 MB) | Maximum size allowed for an individual source file. |
| `SCAN_GIT_TIMEOUT_SECONDS` | `120` (s) | Maximum subprocess execution timeout for git commands. |
| `SCAN_IGNORE_PATTERNS_FILE` | `config/scan_ignore_patterns.yaml` | Path to versioned ignore-patterns configuration file. |

---

## 3. Ignore Patterns File Format Specification

The ignore-patterns configuration (`config/scan_ignore_patterns.yaml`) uses `.gitignore` fnmatch semantics powered by `pathspec`:

```yaml
# Versioned Ignore Patterns Configuration
ignore_patterns:
  # Package Managers & Dependencies
  - "node_modules/**"
  - "vendor/**"
  - ".venv/**"

  # Build Outputs & Generated Assets
  - "dist/**"
  - "build/**"
  - "*.min.js"
  - "*.map"

  # Binary Executables & Archives
  - "*.exe"
  - "*.so"
  - "*.zip"

  # Images & Media Assets
  - "*.png"
  - "*.jpg"
  - "*.pdf"
```

---

## 4. Security & Cleanup Guarantees

1. **Credential Redaction**: Installation access tokens passed in HTTPS clone URLs (`https://x-access-token:{token}@github.com/...`) are intercepted and redacted from subprocess logs, error strings, and exception traces.
2. **Path Traversal Defense**: `read_file` verifies `Path(relative_path).resolve()` remains strictly within `workspace_path.resolve()`.
3. **Guaranteed Workspace Disposal**: Workspace cleanup occurs in a `finally` block in `ScanService`, ensuring disk space is reclaimed on both successful completions and unexpected exceptions.
