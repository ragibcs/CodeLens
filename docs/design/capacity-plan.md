# Capacity & Performance Scaling Plan

## 1. Executive Summary & Production Target Scale

This document establishes the capacity planning, throughput targets, latency Service Level Agreements (SLAs), and infrastructure scaling levers for the **AI Code Review Platform**.

### Target Workload Scale (Baseline Enterprise Deployment):
- **Active Tenant Organizations**: 100 Enterprise Tenants
- **Synchronized Repositories**: 5,000 Repositories
- **Daily Pull Requests Scanned**: 25,000 PR reviews/day (Average: ~18 PRs/min; Peak burst: 200 webhooks/sec)
- **Daily Full Repository Scans**: 500 full scans/day (Scheduled off-peak / manual trigger)
- **Active Developers**: 10,000 concurrent developers across tenants

---

## 2. Service Level Agreements (SLAs) & Latency Targets

### 2.1 API Endpoint Latency Targets (`NFR-002`)
| Endpoint Category | Target p95 Latency | Target p99 Latency | Target Throughput |
|---|---|---|---|
| Read Endpoints (`GET /scans`, `/findings`, `/trends`) | <300 ms | <500 ms | 500 req/sec |
| Write Endpoints (`POST /rulesets`, `/settings`) | <500 ms | <1,000 ms | 50 req/sec |
| Webhook Ingestion (`POST /webhooks/github`) | <50 ms | <100 ms | 200 req/sec |
| Authentication (`POST /auth/github`, `/token`) | <400 ms | <800 ms | 100 req/sec |

### 2.2 Review Job Execution SLAs by Size Tier (`NFR-003`)
| Repository Size Tier | Metric Definition | Target p95 Job Completion Time | Max Timeout |
|---|---|---|---|
| **Small Tier** | <10,000 LOC / <100 files | <2 minutes | 5 minutes |
| **Medium Tier** | 10,000 - 100,000 LOC | <5 minutes | 10 minutes |
| **Large Tier** | 100,000 - 500,000 LOC | <15 minutes | 25 minutes |
| **Monorepo Tier** | >500,000 LOC (with `.reviewignore`) | <30 minutes | 45 minutes |

---

## 3. Queue Bounds & Backpressure Strategy

### 3.1 Redis Queue Depth Limits
The Redis 7 cluster maintains isolated queues for task prioritization:
1. `pr_review_high_priority`: PR-triggered reviews (Max depth: 500 jobs).
2. `full_scan_low_priority`: Scheduled full repository scans (Max depth: 200 jobs).
3. `notification_queue`: Outbound webhooks & Slack alerts (Max depth: 1,000 tasks).

### 3.2 Backpressure & Throttling Rules (`NFR-009`)
- **Tenant Quotas**:
  - Standard Tier Tenants: Maximum 5 concurrent active review jobs.
  - Enterprise Tier Tenants: Maximum 25 concurrent active review jobs.
- **Queue Throttling Actions**:
  - When `pr_review_high_priority` depth > 50: Kubernetes HPA triggers worker autoscaling.
  - When `pr_review_high_priority` depth > 200: Low-priority full repo scans are paused automatically.
  - When `pr_review_high_priority` depth > 500: API Gateway sheds new manual scan triggers with HTTP 429 (`Retry-After: 120`). Inbound GitHub webhooks continue to queue without drop up to Redis RAM capacity.

---

## 4. Compute Scaling & Worker Autoscaling

### 4.1 Worker Pool Sizing & Resource Allocations
- **API Gateway Pods**: 4 pods (2 vCPU, 4 GB RAM each).
- **Baseline Celery Worker Pool**: 10 worker pods (4 vCPU, 8 GB RAM each).
- **Max Autoscaled Celery Worker Pool**: 50 worker pods (4 vCPU, 8 GB RAM each).

### 4.2 Kubernetes Horizontal Pod Autoscaler (HPA) Rules (`NFR-010`)
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: celery-worker-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: celery-worker
  minReplicas: 10
  maxReplicas: 50
  metrics:
  - type: External
    external:
      metric:
        name: redis_queue_depth
      target:
        type: Value
        averageValue: "5"
```
- **Scale-Up Trigger**: Average queue depth per worker > 5 jobs for >2 minutes.
- **Scale-Down Cooldown**: 10 minutes stability window to prevent pod thrashing.

---

## 5. Persistence Capacity & Read/Write Ratios

### 5.1 Database Load Profile (PostgreSQL 16)
- **Read / Write Ratio**: 80% Read / 20% Write
- **Database Provisioning**:
  - Primary Instance: 16 vCPU, 64 GB RAM, Provisioned IOPS SSD (3,000 IOPS).
  - Read Replicas: 2 Read Replicas (16 vCPU, 64 GB RAM) handling dashboard analytics (`FR-019`) and read API queries (`NFR-002`).
- **Connection Pooling**: pgBouncer async pooler capped at 200 active server connections per database node.

### 5.2 Storage Growth Estimates
| Data Category | Target Daily Growth | 1-Year Retention Footprint | Storage Engine |
|---|---|---|---|
| Structured Metadata (Users, Repos, Jobs) | ~50 MB / day | ~18 GB / year | PostgreSQL (Primary) |
| Finding Records (`findings` table) | ~1.5 GB / day | ~550 GB / year | PostgreSQL (Partitioned by Month) |
| Immutable Audit Logs (`audit_logs`) | ~200 MB / day | ~73 GB / year | PostgreSQL (Append-Only) |
| Raw Diffs & Full Report Archives | ~10 GB / day | ~3.6 TB / year | S3 Object Storage (Lifecycle to Glacier at 90d) |

---

## 6. Caching Strategy & TTL Policy

| Cache Entity | Storage Layer | Key Format | TTL | Invalidation Trigger |
|---|---|---|---|---|
| OAuth User Sessions | Redis | `session:{token}` | 15 minutes | User Logout (`FR-003`) |
| Webhook Idempotency | Redis | `webhook:{delivery_uuid}` | 24 hours | Automatic TTL Expiry |
| Tenant Quota Counters | Redis | `quota:{org_id}:{minute}` | 1 minute | Sliding Window Reset |
| Analytics Summaries | Redis | `analytics:{org_id}:30d` | 1 hour | New Scan Completion (`FR-019`) |
| GitHub App Access Tokens | Redis | `gh_app_token:{install_id}`| 50 minutes | GitHub Token Expiry |
