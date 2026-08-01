# External Integration Contracts Specification

## 1. Overview

This document specifies the conceptual request and response integration contracts for external service integrations in the **AI Code Review Platform**:
1. **GitHub Webhook Ingestion API** (Inbound Events)
2. **GitHub Checks & Reviews API** (Outbound Results Synchronization)
3. **Anthropic Claude API via `AIProviderPort`** (Outbound AI Reasoning Engine)

---

## 2. Integration Contract 1: GitHub Webhook Ingestion (`FR-005`, `NFR-004`)

### 2.1 Endpoint & Headers Contract
- **Endpoint**: `POST /api/v1/webhooks/github`
- **Content-Type**: `application/json`
- **Mandatory Headers**:
  - `X-GitHub-Event`: Event name (`pull_request`, `push`, `installation`).
  - `X-GitHub-Delivery`: Unique delivery UUID (`X-GitHub-Delivery: 728b7c32-4d22-4a11-a8bb-e6d812345678`).
  - `X-Hub-Signature-256`: Cryptographic HMAC-SHA256 signature (`sha256=a591a...`).

### 2.2 Inbound Payload Example (`pull_request.opened`)
```json
{
  "action": "opened",
  "number": 42,
  "pull_request": {
    "id": 123456789,
    "html_url": "https://github.com/AcmeCorp/payment-service/pull/42",
    "state": "open",
    "title": "feat(auth): add JWT verification middleware",
    "user": {
      "login": "jrivera",
      "id": 98765
    },
    "head": {
      "sha": "a1b2c3d4e5f67890123456789abcdef012345678",
      "ref": "feat/jwt-auth"
    },
    "base": {
      "sha": "f9e8d7c6b5a43210987654321fedcba098765432",
      "ref": "main"
    }
  },
  "repository": {
    "id": 555666777,
    "name": "payment-service",
    "full_name": "AcmeCorp/payment-service",
    "private": true,
    "owner": {
      "login": "AcmeCorp",
      "id": 111222
    }
  },
  "installation": {
    "id": 998877
  }
}
```

### 2.3 Webhook Response Contracts
- **Success Response (New Event)**: HTTP 202 Accepted `{"status": "queued", "job_id": "job_uuid_1234"}`
- **Duplicate Ignored Response**: HTTP 200 OK `{"status": "duplicate_ignored"}`
- **HMAC Signature Invalid**: HTTP 401 Unauthorized `{"error": "invalid_signature"}`

---

## 3. Integration Contract 2: GitHub Checks API (`FR-006`)

### 3.1 Check Run Creation Payload (`POST /repos/{owner}/{repo}/check-runs`)
```json
{
  "name": "AI Code Review / Platform Scanner",
  "head_sha": "a1b2c3d4e5f67890123456789abcdef012345678",
  "status": "in_progress",
  "started_at": "2026-08-01T21:30:00Z",
  "output": {
    "title": "Code Review Job Initiated",
    "summary": "Analyzing repository diff (2 modified files) with static analysis tools and AI Review Engine."
  }
}
```

### 3.2 Check Run Final Update Payload (`PATCH /repos/{owner}/{repo}/check-runs/{id}`)
```json
{
  "status": "completed",
  "conclusion": "success",
  "completed_at": "2026-08-01T21:31:45Z",
  "output": {
    "title": "Code Review Completed — 2 Findings Identified",
    "summary": "### Review Summary\n- **Static Analysis**: 1 High Security Finding (Bandit)\n- **AI Review Engine**: 1 Medium Performance Suggestion\n- **Quality Score**: 85/100\n",
    "text": "#### Detailed Findings\n1. **[HIGH] Unhandled Exception** at `payment_gateway.py:142`\n2. **[MEDIUM] Inefficient DB Query** at `user_service.py:88`"
  }
}
```

---

## 4. Integration Contract 3: Anthropic Claude API via `AIProviderPort` (`FR-014`, `FR-016`)

### 4.1 Outbound AI Request Payload (Messages API)
- **Model**: `claude-3-6-flash-20260301` (or configured model tier)
- **System Prompt**: Defines strict reviewer role, JSON schema output rules, and hallucination rejection guidelines.
- **User Prompt Payload Structure**:
```json
{
  "context": {
    "repository_name": "AcmeCorp/payment-service",
    "language": "python",
    "ruleset": {
      "min_confidence_score": 0.80,
      "enforce_security_rules": true
    },
    "static_analysis_findings": [
      {
        "tool": "Bandit",
        "rule_id": "B101",
        "severity": "HIGH",
        "file_path": "payment_gateway.py",
        "line": 142,
        "message": "Use of assert detected."
      }
    ],
    "diff": "--- a/payment_gateway.py\n+++ b/payment_gateway.py\n@@ -140,4 +140,5 @@ async def process_payment(amount):\n-    assert amount > 0\n+    if amount <= 0:\n+        raise ValueError('Invalid payment amount')\n"
  }
}
```

### 4.2 Inbound Structured Response Payload (Pydantic Validated JSON)
```json
{
  "findings": [
    {
      "category": "Security",
      "severity": "HIGH",
      "title": "Unhandled Exception in Async Payment Gateway",
      "explanation": "Replacing assert with ValueError is correct, but the caller method lacks an async exception handler, which may cause unhandled HTTP 500 errors in FastAPI.",
      "suggested_diff": "@@ -140,5 +140,7 @@ async def process_payment(amount):\n try:\n     if amount <= 0:\n         raise ValueError('Invalid payment amount')\n except ValueError as e:\n     logger.error('Payment validation failed', error=str(e))\n     raise PaymentProcessingError(str(e))\n",
      "confidence_score": 0.92,
      "file_path": "payment_gateway.py",
      "line_start": 140,
      "line_end": 145
    }
  ]
}
```

### 4.3 Error Handling & Circuit Breaking Rules (`NFR-012`)
- **HTTP 429 Rate Limit**: Activate exponential backoff with full jitter ($\text{Delay} = \text{random}(0, \min(\text{max\_delay}, \text{base} \times 2^{\text{attempt}}))$).
- **Schema Validation Failure**: Retry up to 2 times appending explicit Pydantic schema validation error messages to the prompt.
- **Circuit Breaker Threshold**: If 5 consecutive requests fail with 5xx/429 errors within 1 minute, open circuit breaker for 60 seconds and fall back to static analysis only (`FR-013`).
