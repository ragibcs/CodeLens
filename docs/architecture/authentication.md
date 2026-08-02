# Authentication & Authorization Architecture Specification

## 1. Overview & Architecture Summary

This document specifies the authentication, session management, and Role-Based Access Control (RBAC) architecture for the **AI Code Review Platform**.

- **Authentication Method**: GitHub OAuth 2.0 Authorization Code flow (SSO).
- **Session Tokens**: Short-lived JWT Access Tokens (~15 minutes) signed via HMAC-SHA256 (`HS256`).
- **Refresh Token Rotation**: Long-lived Refresh Tokens (~7 days) stored as cryptographically hashed SHA-256 strings in database table `refresh_tokens`, rotated upon every refresh attempt with token-family reuse breach detection (`NFR-005`).
- **Authorization & RBAC**: Enforced via FastAPI dependency `require_role(*allowed_roles)` checking tenant-scoped `organization_members` roles.

---

## 2. GitHub OAuth 2.0 Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Browser
    participant API as API Gateway (/api/v1/auth)
    participant Redis as Redis Cache
    participant GH as GitHub OAuth & API
    participant DB as PostgreSQL DB

    User->>API: GET /api/v1/auth/github/login
    API->>API: Generate random state CSRF token (32 bytes)
    API->>Redis: SETEX oauth_state:{state} 600 "valid"
    API-->>User: HTTP 307 Redirect to GitHub Authorize URL

    User->>GH: Authenticate & Authorize GitHub App
    GH-->>User: Redirect to /api/v1/auth/github/callback?code={code}&state={state}

    User->>API: GET /api/v1/auth/github/callback?code={code}&state={state}
    API->>Redis: DEL oauth_state:{state}
    alt Invalid CSRF State
        Redis-->>API: 0 (State Not Found)
        API-->>User: HTTP 400 Bad Request (Invalid State)
    else Valid CSRF State
        Redis-->>API: 1 (State Consumed)
        API->>GH: POST /login/oauth/access_token (code, client_id, client_secret)
        GH-->>API: {access_token: "gho_xyz123"}
        API->>GH: GET /user (Bearer gho_xyz123)
        GH-->>API: {id: 12345, login: "jrivera", email: "jrivera@acme.com"}
        API->>DB: Upsert User record
        API->>DB: Insert RefreshToken record (token_hash=SHA256, family_id=UUID)
        API->>DB: Commit Transaction
        API-->>User: HTTP 200 OK {access_token, refresh_token, expires_in: 900}
    end
```

---

## 3. JWT Access Token Claims Schema

Access tokens are signed using the application `SECRET_KEY` and convey identity context:

```json
{
  "sub": "b2c3d4e5-f6a7-8901-2345-6789abcdef01",
  "github_user_id": 123456,
  "username": "jrivera",
  "iat": 1785542400,
  "exp": 1785543300,
  "jti": "e4f5a6b7-c8d9-0123-4567-89abcdef0123",
  "type": "access"
}
```

---

## 4. Refresh Token Rotation & Reuse Breach Detection Policy

1. **Rotation on Use**: Whenever `POST /api/v1/auth/refresh` is called with a valid raw refresh token:
   - The current token record is revoked (`revoked_at = NOW()`).
   - A new raw refresh token is generated and returned to the client.
   - A new `RefreshToken` record is saved under the **same `family_id`**.
2. **Breach Detection & Family Revocation**:
   - If an attacker attempts to replay an already-revoked refresh token (`revoked_at IS NOT NULL`), the system flags a **Token Reuse Breach**.
   - The entire token family (`family_id`) is instantly revoked across all sessions: `UPDATE refresh_tokens SET revoked_at = NOW() WHERE family_id = :family_id`.
   - The API returns HTTP 401 Unauthorized forcing all sessions in that family to re-authenticate (`NFR-005`).

---

## 5. Role-Based Access Control (RBAC) Matrix

The system enforces 4 discrete roles defined in `organization_members`:

| Resource / Endpoint Category | Required Organization Role(s) | Description |
|---|---|---|
| Read Dashboards & Reports | `ADMIN`, `REVIEWER`, `DEVELOPER`, `VIEWER` | View scan histories, reports, trends |
| Provide AI Feedback | `ADMIN`, `REVIEWER`, `DEVELOPER` | Mark suggestions as accepted or false positive |
| Trigger Manual Scans & Adjust Rulesets | `ADMIN`, `REVIEWER` | Run on-demand repo scans, edit linter policies |
| Manage Organization, Members & Billing | `ADMIN` | Invite/remove users, change roles, update GitHub App |

### Route Protection Usage Example:
```python
@router.post("/repositories/{id}/scans")
async def trigger_scan(
    id: UUID,
    current_user: CurrentUser = Depends(require_role(OrganizationRole.ADMIN, OrganizationRole.REVIEWER))
):
    # Only Admin and Reviewer roles can trigger scans
    pass
```
