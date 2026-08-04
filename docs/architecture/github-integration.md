# GitHub Integration Architecture

## Overview
CodeLens integrates with GitHub via a GitHub App. The integration allows CodeLens to authenticate using RS256-signed App JWTs, generate cached Installation Access Tokens, receive webhook events via signed HMAC-SHA256 HTTP POSTs, enforce delivery idempotency, retrieve pull request diffs and repository metadata, and post inline AI code reviews and check run status updates.

---

## 1. GitHub App Required Permission Scopes & Webhook Events

### Repository Permissions
- **Pull requests**: `Read & Write` (Required for fetching diffs, listing changed files, and posting pull request review comments).
- **Checks**: `Read & Write` (Required for creating and updating Check Runs for code review status).
- **Contents**: `Read-only` (Required for fetching repository code files during deep static analysis).
- **Metadata**: `Read-only` (Required by default for repository metadata).

### Organization Permissions
- **Members**: `Read-only` (Required for organization member role synchronization).

### Subscribed Webhook Events
- `installation` (created, deleted, suspend, unsuspend)
- `pull_request` (opened, synchronize, reopened)
- `push` (branch pushes)

---

## 2. Webhook Ingestion & Processing Flow

```mermaid
sequenceDiagram
    autonumber
    actor GitHub as GitHub App Webhooks
    participant Router as POST /api/v1/webhooks/github
    participant HMAC as HMAC-SHA256 Verifier
    participant DB as PostgreSQL (webhook_deliveries)
    participant Service as GithubInstallationService
    participant EventQueue as Event Queue / Celery

    GitHub->>Router: POST /api/v1/webhooks/github (Headers: X-GitHub-Event, X-GitHub-Delivery, X-Hub-Signature-256)
    Router->>HMAC: verify_github_signature(body, X-Hub-Signature-256, GITHUB_WEBHOOK_SECRET)
    alt Invalid Signature
        HMAC-->>Router: False
        Router-->>GitHub: HTTP 401 Unauthorized
    else Valid Signature
        HMAC-->>Router: True
        Router->>DB: Query WebhookDelivery by delivery_uuid (X-GitHub-Delivery)
        alt Duplicate Delivery ID
            DB-->>Router: Existing record found
            Router-->>GitHub: HTTP 202 Accepted {"status": "duplicate_ignored"}
        else New Delivery ID
            Router->>DB: Insert WebhookDelivery(delivery_uuid, event_type)
            alt Event: installation
                Router->>Service: handle_installation_event(event_data)
                Service->>DB: Sync Organization & Repository records
                Router-->>GitHub: HTTP 202 Accepted {"status": "accepted"}
            else Event: pull_request / push
                Router->>EventQueue: Dispatch domain event for background review worker
                Router-->>GitHub: HTTP 202 Accepted {"status": "accepted"}
            end
        end
    end
```

---

## 3. Installation Access Token Lifecycle & Caching

GitHub App authentication uses a two-tier token hierarchy:
1. **App JWT**: Short-lived (max 10 minutes) RS256 JWT generated locally using `GITHUB_APP_ID` and `GITHUB_APP_PRIVATE_KEY`. Used exclusively to authenticate calls to `https://api.github.com/app/installations/{installation_id}/access_tokens`.
2. **Installation Access Token**: Scoped token (expires after 1 hour) returned by GitHub API for performing actions on behalf of a specific installation.

```mermaid
flowchart TD
    A[ScmProviderPort Method Call] --> B{Check InstallationTokenCache}
    B -->|Hit & Valid| C[Return Cached Token]
    B -->|Miss or Near Expiration| D[Generate RS256 App JWT]
    D --> E[POST /app/installations/{id}/access_tokens]
    E -->|201 Created| F[Store Token in Cache with Expiration Buffer]
    F --> G[Return Access Token]
    E -->|404 Not Found| H[Raise InstallationRevokedError]
    E -->|403 Rate Limited| I[Raise RateLimitedError]
```

### Proactive Expiration Buffer
- Tokens expire in 3600 seconds (1 hour).
- `InstallationTokenCache` enforces a default `expiration_buffer_seconds` of 300 seconds (5 minutes).
- If `time.time() + 300 >= expires_at`, the token is invalidated immediately and a fresh Installation Access Token is requested, preventing mid-flight API call expiration errors.

---

## 4. HMAC-SHA256 Webhook Verification Algorithm

1. Every inbound webhook HTTP request from GitHub must contain the header `X-Hub-Signature-256`.
2. The signature header starts with the prefix `sha256=`.
3. The server computes `HMAC-SHA256(raw_request_body, GITHUB_WEBHOOK_SECRET)`.
4. Comparison is performed using `hmac.compare_digest()` to prevent timing attacks.

---

## 5. Idempotency & Rate Limit Resilience

### Delivery Idempotency
- Each webhook payload includes `X-GitHub-Delivery` header containing a unique UUID.
- The `webhook_deliveries` database table stores `delivery_uuid` with a `UNIQUE` constraint.
- Replayed or duplicate webhooks are caught at the database level and safely returned with `HTTP 202 {"status": "duplicate_ignored"}`.

### Error Handling & Rate Limits
- **`RateLimitedError`**: Raised when GitHub API returns HTTP 403 or `X-RateLimit-Remaining: 0`. Contains `retry_after_seconds` for exponential backoff retry logic.
- **`InstallationRevokedError`**: Raised when GitHub App is uninstalled or installation ID is invalid (HTTP 404). Automatically invalidates cached tokens and updates Organization records.
