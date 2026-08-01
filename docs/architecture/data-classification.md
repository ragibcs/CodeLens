# Data Sensitivity & Column Classification Specification

## 1. Overview & Data Sensitivity Levels

This document specifies the enterprise data classification policy for all database tables and columns in the **AI Code Review Platform** database. It ensures compliance with **GDPR**, **SOC 2 Type II**, and enterprise security standards (`NFR-005`, `NFR-008`).

### Data Sensitivity Classification Hierarchy:
1. **`PUBLIC`**: Non-sensitive metadata, public IDs, and open-source system configurations.
2. **`INTERNAL`**: Operational platform metadata (organization IDs, job statuses, repository metrics).
3. **`CONFIDENTIAL`**: User Personally Identifiable Information (PII) such as email addresses, IP addresses, usernames, and proprietary source code diff snippets.
4. **`RESTRICTED`**: Highly sensitive credentials, API keys, OAuth client secrets, and private key material. MUST be encrypted at rest (`NFR-005`).

---

## 2. Table-by-Table Data Classification Matrix

### 2.1 `organizations` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id` | UUID | `INTERNAL` | No | System Identifier |
| `name` | String(255) | `INTERNAL` | No | Tenant Name |
| `slug` | String(255) | `PUBLIC` | No | URL Handle |
| `github_installation_id` | BigInteger | `CONFIDENTIAL` | No | GitHub App Binding ID |
| `created_at`, `updated_at` | Timestamp | `INTERNAL` | No | Metadata |

### 2.2 `users` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id` | UUID | `INTERNAL` | No | System Identifier |
| `github_user_id` | BigInteger | `CONFIDENTIAL` | No | GitHub Account Link (GDPR Subject) |
| `username` | String(255) | `CONFIDENTIAL` | No | User Handle (GDPR Subject) |
| `email` | String(255) | `CONFIDENTIAL` | Yes (at rest in Phase 8) | PII (GDPR Right to be Forgotten) |
| `avatar_url` | String(1024)| `CONFIDENTIAL` | No | User Profile Image URL |
| `is_active` | Boolean | `INTERNAL` | No | Account Status |

### 2.3 `repositories` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id`, `organization_id` | UUID | `INTERNAL` | No | System Identifiers |
| `github_repo_id` | BigInteger | `INTERNAL` | No | GitHub Repo ID |
| `name`, `full_name` | String | `INTERNAL` | No | Repository Names |
| `default_branch` | String(255) | `INTERNAL` | No | Git Metadata |
| `is_private` | Boolean | `INTERNAL` | No | Access Scope |
| `size_tier`, `lines_of_code` | Enum / Int | `INTERNAL` | No | Metrics |

### 2.4 `review_jobs` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id`, `organization_id`, `repository_id` | UUID | `INTERNAL` | No | System Identifiers |
| `status`, `trigger_type` | Enum | `INTERNAL` | No | Job State |
| `commit_sha`, `pr_number` | String / Int | `INTERNAL` | No | Git Metadata |
| `error_message` | Text | `CONFIDENTIAL` | No | May contain path snippets |

### 2.5 `findings` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id`, `organization_id`, `review_job_id` | UUID | `INTERNAL` | No | System Identifiers |
| `source`, `severity`, `status` | Enum | `INTERNAL` | No | Finding Metadata |
| `file_path`, `line_start`, `line_end` | String / Int | `CONFIDENTIAL` | No | Source Code Paths |
| `message` | Text | `CONFIDENTIAL` | No | Finding Details |
| `suggested_fix` | Text | `CONFIDENTIAL` | Yes (Encrypted S3 Blobs) | Proprietary Code Snippets |

### 2.6 `audit_logs` Table
| Column Name | Data Type | Classification Level | Encryption Required | PII / GDPR Impact |
|---|---|---|---|---|
| `id`, `organization_id`, `actor_user_id` | UUID | `INTERNAL` | No | Identifiers |
| `action`, `target_type`, `target_id` | String | `INTERNAL` | No | Action Details |
| `ip_address` | String(45) | `CONFIDENTIAL` | Yes (Hashed in logs) | PII under GDPR |
| `user_agent` | String(512) | `CONFIDENTIAL` | No | Client User Agent |
| `metadata_json` | Text | `CONFIDENTIAL` | No | Event Context |

---

## 3. GDPR Compliance & PII Handling Policies (`NFR-008`)

1. **Right to be Forgotten (Data Erasure)**:
   - When a user requests data erasure under GDPR, calling the PII scrubber service (`Phase 20`) anonymizes `username` and hard-deletes `email` and `avatar_url` from the `users` table while retaining foreign key integrity in `audit_logs` using `actor_user_id = NULL`.
2. **LLM Prompt PII Minimization**:
   - Outbound prompts sent to `AIProviderPort` MUST pass through the PII Scrubber component (`Phase 14`) to redact author emails and IP addresses before transmission.
3. **Secrets Column Encryption (`RESTRICTED` Class)**:
   - OAuth client secrets and GitHub App RSA private keys (introduced in Phase 8) MUST use AES-256-GCM authenticated encryption managed via AWS KMS.
