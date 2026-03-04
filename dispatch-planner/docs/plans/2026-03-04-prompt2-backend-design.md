# Prompt 2 Backend Design

## Problem Statement
Implement the full backend on top of the existing skeleton so Dispatch Planner is end-to-end functional: secure API, async optimization pipeline, OR-Tools PDPTW solver, observability, and tests/CI.

## Constraints and Invariants
- Keep scaffolded infra and Prisma schema as source of truth.
- Follow locked optimizer request/response contract and reason codes.
- Preserve minimal `/health` behavior and Swagger at `/api/docs`.
- Enforce global validation error shape.
- Queue-driven optimization with job tracking and crash recovery.
- No silent feature skipping; blockers must be written to `BLOCKERS.md`.

## Approaches Considered

### Approach A — Big-bang implementation
Implement all modules/endpoints/worker/solver in one sweep, then test at the end.
- Pros: fewer integration loops.
- Cons: high risk of compounded failures and difficult debugging.

### Approach B (Recommended) — Contract-first checkpointed vertical slices
Implement in stable slices: foundation, auth/core dispatcher modules, planning worker, admin/geocode, optimizer solver, then tests/CI.
- Pros: fast feedback, easier isolation of regressions, cleaner dependency ordering.
- Cons: more intermediate verification steps.

### Approach C — Optimizer-first then API adapts
Complete OR-Tools solver first and force API to adapt around it.
- Pros: solver complexity resolved early.
- Cons: higher risk of API contract drift and rework.

**Recommendation:** Approach B.

## Target Architecture

### API (NestJS)
- **Global foundation:**
  - `ConfigModule` global
  - `nestjs-pino` request logging with requestId and latency
  - Global validation pipe (`whitelist`, `transform`)
  - Global exception filter returning locked 400 shape
  - Swagger bearer auth and endpoint annotations
- **Shared core providers:**
  - `PrismaModule` / `PrismaService`
  - `RedisModule` / ioredis client
  - BullMQ queue registration (`optimization`)
  - Routing abstraction in `packages/contracts/index.ts` and `HaversineMatrixProvider` bound to `ROUTING_MATRIX_PROVIDER`
- **Feature modules:**
  - `AuthModule`: login/refresh/me, JWT guard, roles guard, refresh rotation with SHA-256 hash storage
  - `DriversModule`: CRUD + soft delete (`active=false`)
  - `TasksModule`: CRUD + filtering + pagination + CSV all-or-nothing import
  - `AvailabilityModule`: synthetic defaults + upsert overrides
  - `PlanningModule`: optimize enqueue, status polling, plans list/detail
  - `AdminModule`: dependency health and config read/update
  - `GeocodeModule`: cached Nominatim search with Redis rate limit

### Worker Pipeline
- Queue name `optimization`, concurrency 1.
- Startup recovery marks stale running jobs as failed.
- Worker builds optimizer payload from DB (`tasks`, `drivers+availability`, `config`), converts times to seconds since midnight, and POSTs to `OPTIMIZER_URL/optimize`.
- On success: create Plan/Routes/Stops, mark assigned tasks, persist unassigned in snapshot, complete job.
- On failure/timeout: mark job failed with explicit message.

### Optimizer (FastAPI + OR-Tools)
- Replace stub `/optimize` with PDPTW solver.
- Node indexing: depot starts, depot ends, then pickup/dropoff nodes.
- Full matrix from Haversine + speedKmh.
- Time dimension with shifts/windows/service/waiting.
- Conditional capacity dimension.
- Mandatory `AddPickupAndDelivery` precedence.
- `returnToDepot` policy respected.
- Priority-based disjunction penalties + distance minimization secondary.
- Response builder emits routes/stops totals and unassigned reason codes exactly.
- Broad try/except returns `{ status: "failed", error }` and logs traceback.

## Data Flow
1. Dispatcher authenticates and manages drivers/tasks/availability.
2. Dispatcher triggers optimization by date.
3. API creates `OptimizationJob(queued)` and enqueues BullMQ job.
4. Worker transitions job to running, builds payload, calls optimizer.
5. Optimizer solves PDPTW and returns contract-compliant result.
6. Worker persists plan/routes/stops/task statuses, writes snapshots, marks completed/failed.
7. Client polls job status and reads plan detail.

## Error Handling and Safety
- Unified validation and HTTP error surface.
- 409 conflict for cancelling assigned tasks.
- CSV import validates all rows before persistence.
- Optimizer timeout and exceptions translated to job failure and reason codes.
- Geocode external call guarded by rate limiting + timeout.
- Redis/DB/optimizer health reported without crashing admin endpoint.

## Testing Strategy
- API unit tests:
  - Auth refresh token rotation behavior.
  - Task filtering query composition.
- API integration test:
  - login → task create → optimize enqueue → status poll → plan detail assertions.
- Optimizer pytest:
  - health check, solvable route case, infeasible window case.
- CI:
  - lint, typecheck, unit tests, integration tests with postgres+redis services, optimizer pytest.

## Implementation Checkpoints
1. Foundation and shared infrastructure.
2. Auth + roles/guards.
3. Drivers/tasks/availability endpoints.
4. Planning endpoints + BullMQ worker.
5. Admin + geocode.
6. Optimizer OR-Tools implementation.
7. Tests and CI.
8. End-to-end checklist verification + `BLOCKERS.md`.

## Approval and Execution Note
User interaction is currently unavailable; proceeding autonomously with the recommended checkpoint-based approach.
