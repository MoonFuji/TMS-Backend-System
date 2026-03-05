# Prompt 3 Frontend Integration Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Align backend responses and remaining MVP endpoints with frontend contract while preserving existing working flows.

**Architecture:** Introduce global response/exception adapters (interceptor/filter) for uniform envelopes, then extend modules incrementally (auth, planning/dispatcher, admin, driver stubs) with targeted Prisma migration and focused verification. Avoid refactors and optimizer changes.

**Tech Stack:** NestJS 10, Prisma 5, PostgreSQL, BullMQ/Redis, Jest/Supertest, pnpm, Docker Compose.

---

### Task 1: Global envelope and exception mapping
**Files:**
- Create: `apps/api/src/common/interceptors/transform-response.interceptor.ts`
- Create: `apps/api/src/common/filters/http-exception.filter.ts`
- Modify: `apps/api/src/main.ts`

### Task 2: Auth contract additions
**Files:**
- Modify: `apps/api/src/auth/auth.controller.ts`
- Modify: `apps/api/src/auth/auth.service.ts`
- Modify: `apps/api/src/auth/dto/*.ts`
- Modify: `apps/api/src/common/guards/jwt.strategy.ts`

### Task 3: Prisma schema + migration + seed
**Files:**
- Modify: `apps/api/prisma/schema.prisma`
- Create: `apps/api/prisma/migrations/*_prompt3_frontend_alignment/migration.sql`
- Modify: `apps/api/prisma/seed.ts`

### Task 4: Dispatcher planning additions
**Files:**
- Modify: `apps/api/src/planning/planning.controller.ts`
- Modify: `apps/api/src/planning/planning.service.ts`
- Create: `apps/api/src/planning/dto/*.ts` (publish, stop-status, monitor, reports)

### Task 5: Driver app stubs
**Files:**
- Create: `apps/api/src/driver-app/driver-app.module.ts`
- Create: `apps/api/src/driver-app/driver-app.controller.ts`
- Modify: `apps/api/src/app.module.ts`

### Task 6: Admin users endpoints
**Files:**
- Modify: `apps/api/src/admin/admin.controller.ts`
- Modify: `apps/api/src/admin/admin.service.ts`
- Create: `apps/api/src/admin/dto/user-*.dto.ts`

### Task 7: Rate limiting policy and headers
**Files:**
- Modify: `apps/api/src/app.module.ts`
- Modify: `apps/api/src/auth/auth.controller.ts`
- Create/Modify: `apps/api/src/common/guards/throttler.guard.ts`

### Task 8: Validation and verification
**Files:**
- Modify tests as needed in `apps/api/src/**/*.spec.ts` and `apps/api/test/*.e2e-spec.ts`
- Modify: `.github/workflows/ci.yml` only if required by new commands

### Task 9: Final checklist run
Commands:
- `pnpm --filter api build`
- `pnpm --filter api prisma migrate deploy`
- `pnpm --filter api prisma db seed`
- `pnpm --filter api test`
- `pnpm --filter api test:e2e`
- Contract curl checks for new endpoints and envelope.
