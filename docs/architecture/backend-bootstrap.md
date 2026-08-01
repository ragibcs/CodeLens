# Backend Infrastructure Bootstrap Specification

## 1. Overview & Startup Lifecycle

This document specifies the bootstrap sequence, configuration variable contract, and operational health check interpretation for the **AI Code Review Platform** backend service (`FastAPI`).

---

## 2. Application Startup Sequence

The backend application boots using the Application Factory pattern (`create_app()`) combined with an async `lifespan` context manager:

```
[Application Startup]
        |
        v
1. Load Settings (Pydantic Settings / .env validation)
        |
        v
2. Instantiate FastAPI(title, version, lifespan)
        |
        v
3. Wire Middlewares (Request-ID Correlation -> CORS Allow-List)
        |
        v
4. Register Exception Handlers (ConfigError, Global Unhandled Exceptions)
        |
        v
5. Include API Routers (/api/v1/health)
        |
        v
6. Lifespan Entry:
   ├── Configure Structlog (JSON in Prod/Staging, Console in Dev)
   ├── Initialize Async SQLAlchemy Engine & Session Factory (asyncpg)
   └── Initialize Async Redis Client Pool (PING validation)
        |
        v
[Serving HTTP Requests]
```

---

## 3. Configuration Variables Specification

All application settings are managed via `app.infrastructure.config.settings.Settings`.

| Variable Name | Type | Required | Default Value | Description |
|---|---|---|---|---|
| `ENVIRONMENT` | `str` | No | `development` | Runtime environment (`development`, `staging`, `production`, `testing`) |
| `LOG_LEVEL` | `str` | No | `INFO` | Structlog verbosity level (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `SECRET_KEY` | `str` | Yes (in Prod) | `change-me-to-a-secure...` | JWT secret key (must be ≥32 chars in production/staging) |
| `JWT_ALGORITHM` | `str` | No | `HS256` | Cryptographic algorithm for JWT signing |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `int` | No | `15` | Expiration lifetime for short-lived access tokens |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `int` | No | `7` | Expiration lifetime for refresh tokens |
| `DATABASE_URL` | `str` | Yes | `postgresql+asyncpg://...` | Connection URL for PostgreSQL using `asyncpg` driver |
| `DB_POOL_SIZE` | `int` | No | `20` | Primary SQLAlchemy async connection pool size |
| `DB_MAX_OVERFLOW` | `int` | No | `10` | Maximum overflow connections above pool size |
| `DB_POOL_TIMEOUT` | `int` | No | `30` | Connection pool checkout timeout in seconds |
| `REDIS_URL` | `str` | Yes | `redis://localhost:6379/0` | Connection URL for Redis queue and session cache |
| `ANTHROPIC_API_KEY` | `str` | Yes (in Prod) | `sk-ant-api03-...` | API key for Anthropic Claude SDK adapter |
| `GITHUB_CLIENT_ID` | `str` | No | `""` | GitHub OAuth App Client ID |
| `GITHUB_CLIENT_SECRET` | `str` | No | `""` | GitHub OAuth App Client Secret |
| `GITHUB_APP_ID` | `int` | No | `0` | GitHub App Integration ID |
| `GITHUB_APP_PRIVATE_KEY` | `str` | No | `""` | RSA Private Key for GitHub App authentication |
| `GITHUB_WEBHOOK_SECRET` | `str` | No | `""` | Secret key for verifying GitHub webhook HMAC signatures |
| `CORS_ORIGINS` | `List[str]`| No | `["http://localhost:3000"]` | Whitelisted origins allowed for CORS cross-origin requests |
| `HEALTH_CHECK_TIMEOUT_SECONDS` | `float`| No | `2.0` | Timeout per dependency check in `/api/v1/health` |

---

## 4. Operational Health Check Guide (`/api/v1/health`)

The health endpoint exposed at `GET /api/v1/health` provides continuous probes for load balancers and Kubernetes liveness/readiness monitors.

### 4.1 Response Specifications
- **HTTP 200 OK (System Healthy)**: Returned when both PostgreSQL (`SELECT 1`) and Redis (`PING`) respond within `HEALTH_CHECK_TIMEOUT_SECONDS`.
  ```json
  {
    "status": "healthy",
    "timestamp": "2026-08-02T00:00:00Z",
    "dependencies": {
      "database": "healthy",
      "redis": "healthy"
    }
  }
  ```
- **HTTP 503 Service Unavailable (System Degraded)**: Returned if either database or Redis check fails or times out.
  ```json
  {
    "status": "degraded",
    "timestamp": "2026-08-02T00:00:00Z",
    "dependencies": {
      "database": "unhealthy",
      "redis": "healthy"
    }
  }
  ```

### 4.2 Monitoring Recommendations
- **Kubernetes Liveness Probe**: Target `/api/v1/health` with `initialDelaySeconds: 15`, `periodSeconds: 10`.
- **Kubernetes Readiness Probe**: Target `/api/v1/health` to prevent routing traffic to worker nodes with disconnected databases or Redis instances.
