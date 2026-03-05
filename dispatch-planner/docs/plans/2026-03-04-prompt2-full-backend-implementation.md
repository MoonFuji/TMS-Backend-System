# Prompt 2 Full Backend Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Deliver the full Prompt 2 backend: authenticated dispatcher/admin API, async optimization pipeline, OR-Tools PDPTW solver, geocoding/cache/rate-limit, and complete automated validation.

**Architecture:** Keep a strict boundary between API orchestration (NestJS) and optimization compute (FastAPI). NestJS owns auth, persistence, queue orchestration, status endpoints, and contract mapping; FastAPI owns matrix + OR-Tools solving and returns only contract-compliant payloads. Implement with TDD in vertical slices so each module is production-safe before moving to the next.

**Tech Stack:** NestJS 10, Prisma 5/PostgreSQL, BullMQ + Redis, FastAPI + OR-Tools, Jest + Supertest, pytest + httpx, pnpm workspaces, GitHub Actions.

---

## Execution Notes
- Keep changes minimal and contract-first (DRY/YAGNI).
- Use `@dispatching-parallel-agents` when unrelated test failures appear in different modules.
- Keep commits frequent (one commit per task).

### Task 1: API dependencies, scripts, and test harness

**Files:**
- Modify: `apps/api/package.json`
- Create: `apps/api/test/jest-e2e.json`
- Create: `apps/api/test/app.health.e2e-spec.ts`
- Create: `apps/api/test/setup-e2e.ts`

**Step 1: Write the failing test**

```ts
// apps/api/test/app.health.e2e-spec.ts
import request from 'supertest';
import { Test } from '@nestjs/testing';
import { INestApplication } from '@nestjs/common';
import { AppModule } from '../src/app.module';

describe('Health + docs (e2e)', () => {
  let app: INestApplication;

  beforeAll(async () => {
    const moduleRef = await Test.createTestingModule({ imports: [AppModule] }).compile();
    app = moduleRef.createNestApplication();
    await app.init();
  });

  it('/health returns 200', () => request(app.getHttpServer()).get('/health').expect(200));
  it('/api/docs returns 200', () => request(app.getHttpServer()).get('/api/docs').expect(200));
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- app.health.e2e-spec.ts`
Expected: FAIL (missing test scripts/config/deps).

**Step 3: Write minimal implementation**

```json
// apps/api/package.json (scripts/deps excerpts)
{
  "scripts": {
    "test": "jest",
    "test:e2e": "jest --config test/jest-e2e.json",
    "lint": "eslint \"{src,test}/**/*.ts\"",
    "typecheck": "tsc --noEmit"
  },
  "dependencies": {
    "@nestjs/throttler": "^5.0.0",
    "axios": "^1.7.0",
    "csv-parse": "^5.5.6",
    "multer": "^1.4.5-lts.1"
  },
  "devDependencies": {
    "@nestjs/testing": "^10.0.0",
    "@types/multer": "^1.4.12",
    "@types/supertest": "^6.0.2",
    "jest": "^29.7.0",
    "supertest": "^7.0.0",
    "ts-jest": "^29.2.5"
  }
}
```

**Step 4: Run test to verify it passes**

Run: `pnpm install && pnpm --filter api test:e2e -- app.health.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/package.json apps/api/test/jest-e2e.json apps/api/test/setup-e2e.ts apps/api/test/app.health.e2e-spec.ts
git commit -m "test(api): bootstrap e2e harness"
```

### Task 2: Global app foundation (prefix, logging, validation shape, swagger bearer)

**Files:**
- Modify: `apps/api/src/main.ts`
- Modify: `apps/api/src/app.module.ts`
- Create: `apps/api/src/common/filters/http-exception.filter.ts`
- Create: `apps/api/src/common/types/validation-error.type.ts`

**Step 1: Write the failing test**

```ts
// apps/api/test/validation-shape.e2e-spec.ts
it('returns unified 400 validation shape', async () => {
  const res = await request(app.getHttpServer())
    .post('/api/dispatcher/drivers')
    .send({ name: 'x' });
  expect(res.status).toBe(400);
  expect(res.body).toEqual(
    expect.objectContaining({
      statusCode: 400,
      message: 'Validation failed',
      errors: expect.any(Array),
    }),
  );
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- validation-shape.e2e-spec.ts`
Expected: FAIL (default Nest error shape).

**Step 3: Write minimal implementation**

```ts
// main.ts excerpt
app.setGlobalPrefix('api', { exclude: ['health'] });
app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true }));
app.useGlobalFilters(new HttpExceptionFilter());

const config = new DocumentBuilder()
  .setTitle('Dispatch Planner API')
  .setVersion('1.0')
  .addBearerAuth()
  .build();
```

```ts
// common/filters/http-exception.filter.ts (shape excerpt)
return response.status(statusCode).json({
  statusCode,
  message: 'Validation failed',
  errors,
});
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test:e2e -- validation-shape.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/main.ts apps/api/src/app.module.ts apps/api/src/common/filters/http-exception.filter.ts apps/api/src/common/types/validation-error.type.ts apps/api/test/validation-shape.e2e-spec.ts
git commit -m "feat(api): add global error and swagger foundation"
```

### Task 3: Shared infrastructure modules (Prisma + Redis)

**Files:**
- Create: `apps/api/src/prisma/prisma.module.ts`
- Create: `apps/api/src/prisma/prisma.service.ts`
- Create: `apps/api/src/redis/redis.module.ts`
- Create: `apps/api/src/redis/redis.service.ts`
- Modify: `apps/api/src/app.module.ts`
- Test: `apps/api/src/prisma/prisma.service.spec.ts`

**Step 1: Write the failing test**

```ts
it('connects prisma on module init', async () => {
  const service = new PrismaService();
  const spy = jest.spyOn(service, '$connect').mockResolvedValue();
  await service.onModuleInit();
  expect(spy).toHaveBeenCalled();
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- prisma.service.spec.ts`
Expected: FAIL (PrismaService not implemented).

**Step 3: Write minimal implementation**

```ts
@Injectable()
export class PrismaService extends PrismaClient implements OnModuleInit, OnModuleDestroy {
  async onModuleInit() { await this.$connect(); }
  async onModuleDestroy() { await this.$disconnect(); }
}
```

```ts
@Injectable()
export class RedisService {
  readonly client = new Redis(process.env.REDIS_URL!);
}
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- prisma.service.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/prisma apps/api/src/redis apps/api/src/app.module.ts apps/api/src/prisma/prisma.service.spec.ts
git commit -m "feat(api): add prisma and redis modules"
```

### Task 4: Shared routing contracts + Haversine provider

**Files:**
- Modify: `packages/contracts/index.ts`
- Create: `apps/api/src/routing/routing.constants.ts`
- Create: `apps/api/src/routing/haversine.provider.ts`
- Create: `apps/api/src/routing/routing.module.ts`
- Test: `apps/api/src/routing/haversine.provider.spec.ts`

**Step 1: Write the failing test**

```ts
it('returns square distance/duration matrices', async () => {
  const p = new HaversineMatrixProvider();
  const m = await p.getMatrix([{ lat: 36.7372, lng: 3.0865 }, { lat: 36.74, lng: 3.09 }]);
  expect(m.distances).toHaveLength(2);
  expect(m.durations[0][1]).toBeGreaterThan(0);
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- haversine.provider.spec.ts`
Expected: FAIL (provider/contracts missing).

**Step 3: Write minimal implementation**

```ts
// packages/contracts/index.ts
export interface RoutingMatrixProvider { getMatrix(points: LatLng[]): Promise<RoutingMatrix>; }
export interface LatLng { lat: number; lng: number; }
export interface RoutingMatrix { durations: number[][]; distances: number[][]; }
```

```ts
// routing.constants.ts
export const ROUTING_MATRIX_PROVIDER = 'ROUTING_MATRIX_PROVIDER';
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- haversine.provider.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add packages/contracts/index.ts apps/api/src/routing apps/api/src/routing/haversine.provider.spec.ts
git commit -m "feat(api): add routing matrix abstraction"
```

### Task 5: Auth login + JWT me endpoint

**Files:**
- Create: `apps/api/src/auth/auth.module.ts`
- Create: `apps/api/src/auth/auth.controller.ts`
- Create: `apps/api/src/auth/auth.service.ts`
- Create: `apps/api/src/auth/dto/login.dto.ts`
- Create: `apps/api/src/auth/jwt.strategy.ts`
- Create: `apps/api/src/common/guards/jwt-auth.guard.ts`
- Create: `apps/api/src/common/decorators/current-user.decorator.ts`
- Test: `apps/api/src/auth/auth.service.spec.ts`

**Step 1: Write the failing test**

```ts
it('login returns access+refresh tokens and user payload', async () => {
  prisma.user.findUnique.mockResolvedValue({ id: 'u1', email: 'dispatcher@example.com', passwordHash: hash, role: 'DISPATCHER' });
  const out = await service.login({ email: 'dispatcher@example.com', password: 'Dispatch1234!' });
  expect(out.accessToken).toBeDefined();
  expect(out.refreshToken).toBeDefined();
  expect(out.user.email).toBe('dispatcher@example.com');
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- auth.service.spec.ts -t "login returns"`
Expected: FAIL (AuthService missing).

**Step 3: Write minimal implementation**

```ts
// auth.service.ts (excerpt)
const user = await this.prisma.user.findUnique({ where: { email: dto.email } });
if (!user || !(await bcrypt.compare(dto.password, user.passwordHash))) throw new UnauthorizedException();
const accessToken = await this.jwt.signAsync({ sub: user.id, role: user.role, email: user.email }, { expiresIn: process.env.JWT_ACCESS_EXPIRES_IN ?? '15m' });
const refreshToken = await this.jwt.signAsync({ sub: user.id, type: 'refresh' }, { expiresIn: process.env.JWT_REFRESH_EXPIRES_IN ?? '7d' });
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- auth.service.spec.ts -t "login returns"`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/auth apps/api/src/common/guards/jwt-auth.guard.ts apps/api/src/common/decorators/current-user.decorator.ts apps/api/src/auth/auth.service.spec.ts
git commit -m "feat(auth): implement login and me endpoint"
```

### Task 6: Auth refresh token rotation (required unit test)

**Files:**
- Modify: `apps/api/src/auth/auth.service.ts`
- Create: `apps/api/src/auth/dto/refresh.dto.ts`
- Modify: `apps/api/src/auth/auth.service.spec.ts`

**Step 1: Write the failing test**

```ts
it('rotates refresh tokens', async () => {
  const out = await service.refresh({ refreshToken: validRefreshToken });
  expect(prisma.refreshToken.update).toHaveBeenCalledWith(expect.objectContaining({ data: expect.objectContaining({ revokedAt: expect.any(Date) }) }));
  expect(prisma.refreshToken.create).toHaveBeenCalled();
  expect(out.accessToken).toBeDefined();
  expect(out.refreshToken).toBeDefined();
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- auth.service.spec.ts -t "rotates refresh tokens"`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
// refresh flow excerpt
const payload = await this.jwt.verifyAsync(dto.refreshToken);
const tokenHash = createHash('sha256').update(dto.refreshToken).digest('hex');
const stored = await this.prisma.refreshToken.findFirst({ where: { tokenHash, revokedAt: null, expiresAt: { gt: new Date() } } });
await this.prisma.refreshToken.update({ where: { id: stored.id }, data: { revokedAt: new Date() } });
// issue + store new token hash
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- auth.service.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/auth/auth.service.ts apps/api/src/auth/dto/refresh.dto.ts apps/api/src/auth/auth.service.spec.ts
git commit -m "feat(auth): implement refresh token rotation"
```

### Task 7: Roles system and guards

**Files:**
- Create: `apps/api/src/common/decorators/roles.decorator.ts`
- Create: `apps/api/src/common/guards/roles.guard.ts`
- Modify: `apps/api/src/auth/auth.module.ts`
- Test: `apps/api/src/common/guards/roles.guard.spec.ts`

**Step 1: Write the failing test**

```ts
it('denies user without required role', () => {
  // mock reflector -> [Role.ADMIN], request.user.role -> DISPATCHER
  expect(() => guard.canActivate(ctx as any)).toThrow(ForbiddenException);
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- roles.guard.spec.ts`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
export const Roles = (...roles: Role[]) => SetMetadata('roles', roles);
```

```ts
const required = this.reflector.getAllAndOverride<Role[]>('roles', [context.getHandler(), context.getClass()]);
if (!required) return true;
if (!required.includes(request.user.role)) throw new ForbiddenException();
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- roles.guard.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/common/decorators/roles.decorator.ts apps/api/src/common/guards/roles.guard.ts apps/api/src/auth/auth.module.ts apps/api/src/common/guards/roles.guard.spec.ts
git commit -m "feat(auth): add role-based authorization"
```

### Task 8: Drivers module (CRUD + soft delete)

**Files:**
- Create: `apps/api/src/drivers/drivers.module.ts`
- Create: `apps/api/src/drivers/drivers.controller.ts`
- Create: `apps/api/src/drivers/drivers.service.ts`
- Create: `apps/api/src/drivers/dto/create-driver.dto.ts`
- Create: `apps/api/src/drivers/dto/update-driver.dto.ts`
- Test: `apps/api/test/drivers.e2e-spec.ts`

**Step 1: Write the failing test**

```ts
it('DELETE /api/dispatcher/drivers/:id soft deletes and returns 204', async () => {
  await request(app.getHttpServer()).delete(`/api/dispatcher/drivers/${driverId}`).set('Authorization', `Bearer ${token}`).expect(204);
  expect(await prisma.driver.findUnique({ where: { id: driverId } })).toMatchObject({ active: false });
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- drivers.e2e-spec.ts`
Expected: FAIL (routes missing).

**Step 3: Write minimal implementation**

```ts
@UseGuards(JwtAuthGuard, RolesGuard)
@Roles(Role.ADMIN, Role.DISPATCHER)
@Controller('dispatcher/drivers')
export class DriversController { /* GET/POST/PATCH/DELETE -> service */ }
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test:e2e -- drivers.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/drivers apps/api/test/drivers.e2e-spec.ts
git commit -m "feat(drivers): add dispatcher driver endpoints"
```

### Task 9: Tasks module list/filter/create/update/cancel (required filter unit test)

**Files:**
- Create: `apps/api/src/tasks/tasks.module.ts`
- Create: `apps/api/src/tasks/tasks.controller.ts`
- Create: `apps/api/src/tasks/tasks.service.ts`
- Create: `apps/api/src/tasks/dto/create-task.dto.ts`
- Create: `apps/api/src/tasks/dto/update-task.dto.ts`
- Create: `apps/api/src/tasks/dto/list-tasks.dto.ts`
- Test: `apps/api/src/tasks/tasks.service.spec.ts`
- Test: `apps/api/test/tasks.e2e-spec.ts`

**Step 1: Write the failing test**

```ts
it('builds where clause for status + date range', async () => {
  await service.findAll({ status: 'pending', dateFrom: '2024-01-01', dateTo: '2024-01-31', page: 1, limit: 20 });
  expect(prisma.task.findMany).toHaveBeenCalledWith(expect.objectContaining({
    where: expect.objectContaining({
      status: 'pending',
      pickupWindowStart: { gte: new Date('2024-01-01'), lte: new Date('2024-01-31') },
    }),
  }));
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- tasks.service.spec.ts -t "builds where clause"`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
const where: Prisma.TaskWhereInput = {
  ...(query.status ? { status: query.status } : {}),
  ...(query.search ? {
    OR: [
      { title: { contains: query.search, mode: 'insensitive' } },
      { pickupAddress: { contains: query.search, mode: 'insensitive' } },
      { dropoffAddress: { contains: query.search, mode: 'insensitive' } },
    ],
  } : {}),
};
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- tasks.service.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/tasks apps/api/src/tasks/tasks.service.spec.ts apps/api/test/tasks.e2e-spec.ts
git commit -m "feat(tasks): add task CRUD and filtering"
```

### Task 10: Tasks CSV import (all-or-nothing)

**Files:**
- Modify: `apps/api/src/tasks/tasks.controller.ts`
- Modify: `apps/api/src/tasks/tasks.service.ts`
- Create: `apps/api/src/tasks/dto/import-error.dto.ts`
- Test: `apps/api/test/tasks-import.e2e-spec.ts`

**Step 1: Write the failing test**

```ts
it('rejects CSV with one invalid row and persists nothing', async () => {
  const before = await prisma.task.count();
  const res = await request(app.getHttpServer())
    .post('/api/dispatcher/tasks/import')
    .set('Authorization', `Bearer ${token}`)
    .attach('file', Buffer.from(csvWithOneBadRow), 'tasks.csv');
  expect(res.status).toBe(400);
  expect(res.body.imported).toBe(0);
  expect(await prisma.task.count()).toBe(before);
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- tasks-import.e2e-spec.ts`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
@UseInterceptors(FileInterceptor('file'))
@Post('import')
async importCsv(@UploadedFile() file: Express.Multer.File) {
  const rows = await parseCsv(file.buffer);
  const validation = this.tasksService.validateImportRows(rows);
  if (validation.errors.length) throw new BadRequestException({ imported: 0, errors: validation.errors });
  return this.tasksService.importRows(rows);
}
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test:e2e -- tasks-import.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/tasks apps/api/test/tasks-import.e2e-spec.ts
git commit -m "feat(tasks): add csv import with transactional validation"
```

### Task 11: Availability module

**Files:**
- Create: `apps/api/src/availability/availability.module.ts`
- Create: `apps/api/src/availability/availability.controller.ts`
- Create: `apps/api/src/availability/availability.service.ts`
- Create: `apps/api/src/availability/dto/update-availability.dto.ts`
- Test: `apps/api/test/availability.e2e-spec.ts`

**Step 1: Write the failing test**

```ts
it('GET availability returns synthetic defaults for active drivers', async () => {
  const res = await request(app.getHttpServer())
    .get(`/api/dispatcher/availability?date=${today}`)
    .set('Authorization', `Bearer ${token}`)
    .expect(200);
  expect(res.body.length).toBeGreaterThanOrEqual(1);
  expect(res.body[0]).toEqual(expect.objectContaining({ available: true }));
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- availability.e2e-spec.ts`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
const existing = await this.prisma.availability.findMany({ where: { date, driverId: { in: driverIds } } });
return activeDrivers.map((d) => existing.find((a) => a.driverId === d.id) ?? {
  driverId: d.id, date, available: true, shiftStartOverride: null, shiftEndOverride: null,
});
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test:e2e -- availability.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/availability apps/api/test/availability.e2e-spec.ts
git commit -m "feat(availability): add availability read and upsert"
```

### Task 12: Planning endpoints (optimize enqueue, status, plan list/detail)

**Files:**
- Create: `apps/api/src/planning/planning.module.ts`
- Create: `apps/api/src/planning/planning.controller.ts`
- Create: `apps/api/src/planning/planning.service.ts`
- Create: `apps/api/src/planning/dto/optimize.dto.ts`
- Create: `apps/api/src/planning/dto/job-status.dto.ts`
- Test: `apps/api/src/planning/planning.service.spec.ts`

**Step 1: Write the failing test**

```ts
it('creates queued optimization job when inputs are valid', async () => {
  const out = await service.optimize({ date: '2026-01-15', returnToDepot: false }, currentUser);
  expect(out.status).toBe('queued');
  expect(queue.add).toHaveBeenCalledWith('optimization', expect.objectContaining({ jobId: out.jobId }));
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- planning.service.spec.ts -t "creates queued optimization job"`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
const job = await this.prisma.optimizationJob.create({ data: { status: 'queued', createdById: user.id } });
await this.optimizationQueue.add('optimization', { jobId: job.id, date: dto.date, returnToDepot: dto.returnToDepot ?? false });
return { jobId: job.id, status: 'queued', startedAt: null, estimatedTimeSeconds: config.maxSolveSeconds + 30 };
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- planning.service.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/planning apps/api/src/planning/planning.service.spec.ts
git commit -m "feat(planning): add optimize queue and status endpoints"
```

### Task 13: BullMQ optimization worker + crash recovery

**Files:**
- Create: `apps/api/src/planning/optimization.queue.ts`
- Create: `apps/api/src/planning/optimization.worker.ts`
- Create: `apps/api/src/planning/worker-recovery.service.ts`
- Modify: `apps/api/src/planning/planning.module.ts`
- Test: `apps/api/src/planning/optimization.worker.spec.ts`

**Step 1: Write the failing test**

```ts
it('marks job completed and persists plan/routes/stops on optimizer success', async () => {
  axios.post = jest.fn().mockResolvedValue({ data: optimizerFixture });
  await worker.process({ name: 'optimization', data: { jobId, date, returnToDepot: false } } as any);
  expect(prisma.plan.create).toHaveBeenCalled();
  expect(prisma.optimizationJob.update).toHaveBeenCalledWith(expect.objectContaining({ data: expect.objectContaining({ status: 'completed' }) }));
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- optimization.worker.spec.ts`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
const worker = new Worker('optimization', async (job) => {
  await this.prisma.optimizationJob.update({ where: { id: job.data.jobId }, data: { status: 'running', startedAt: new Date(), progressPercent: 10 } });
  // build payload -> axios.post -> persist Plan/Route/Stop -> update statuses
}, { concurrency: 1, connection: this.redis.client });
```

```ts
// recovery service onModuleInit
await this.prisma.optimizationJob.updateMany({
  where: { status: 'running', startedAt: { lt: new Date(Date.now() - 5 * 60 * 1000) } },
  data: { status: 'failed', error: 'Worker crashed', finishedAt: new Date() },
});
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- optimization.worker.spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/planning apps/api/src/planning/optimization.worker.spec.ts
git commit -m "feat(planning): add optimization worker and recovery"
```

### Task 14: Admin and Geocode modules

**Files:**
- Create: `apps/api/src/admin/admin.module.ts`
- Create: `apps/api/src/admin/admin.controller.ts`
- Create: `apps/api/src/admin/admin.service.ts`
- Create: `apps/api/src/geocode/geocode.module.ts`
- Create: `apps/api/src/geocode/geocode.controller.ts`
- Create: `apps/api/src/geocode/geocode.service.ts`
- Test: `apps/api/test/admin.e2e-spec.ts`
- Test: `apps/api/src/geocode/geocode.service.spec.ts`

**Step 1: Write the failing test**

```ts
it('returns cached geocode result when not expired', async () => {
  prisma.geocodeCache.findUnique.mockResolvedValue({ normalizedQuery: 'algiers', results: [{ displayName: 'Algiers' }], expiresAt: futureDate });
  const out = await service.search('  Algiers ', 5);
  expect(axios.get).not.toHaveBeenCalled();
  expect(out[0].displayName).toBe('Algiers');
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test -- geocode.service.spec.ts`
Expected: FAIL.

**Step 3: Write minimal implementation**

```ts
const normalized = q.toLowerCase().trim().replace(/\s+/g, ' ');
const cached = await this.prisma.geocodeCache.findUnique({ where: { normalizedQuery: normalized } });
if (cached && cached.expiresAt > new Date()) return cached.results as GeocodeResult[];
await this.consumeRateToken();
const res = await axios.get(`${process.env.NOMINATIM_URL}/search`, { params: { q, limit, format: 'json', addressdetails: 0 }, headers: { 'User-Agent': 'dispatch-planner/1.0' }, timeout: 3000 });
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test -- geocode.service.spec.ts && pnpm --filter api test:e2e -- admin.e2e-spec.ts`
Expected: PASS.

**Step 5: Commit**

```bash
git add apps/api/src/admin apps/api/src/geocode apps/api/test/admin.e2e-spec.ts apps/api/src/geocode/geocode.service.spec.ts
git commit -m "feat(admin-geocode): add admin health/config and geocode caching"
```

### Task 15: Optimizer FastAPI PDPTW implementation + pytest

**Files:**
- Modify: `apps/optimizer/main.py`
- Modify: `apps/optimizer/requirements.txt`
- Create: `apps/optimizer/tests/test_health.py`
- Create: `apps/optimizer/tests/test_optimize_success.py`
- Create: `apps/optimizer/tests/test_optimize_infeasible.py`

**Step 1: Write the failing test**

```py
# apps/optimizer/tests/test_optimize_success.py
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_optimize_returns_route_for_simple_case():
    payload = {
        "jobId": "job-1",
        "config": {"maxSolveSeconds": 5, "speedKmh": 40, "returnToDepot": False},
        "drivers": [{"id": "d1", "shiftStartS": 28800, "shiftEndS": 61200, "depotLat": 36.7372, "depotLng": 3.0865, "capacityUnits": None}],
        "tasks": [{"id": "t1", "priority": "normal", "pickupLat": 36.74, "pickupLng": 3.09, "pickupWindowStartS": 32400, "pickupWindowEndS": 36000, "pickupServiceS": 300, "dropoffLat": 36.75, "dropoffLng": 3.1, "dropoffDeadlineS": 54000, "dropoffServiceS": 300, "capacityUnits": 1}],
    }
    res = client.post('/optimize', json=payload)
    assert res.status_code == 200
    body = res.json()
    assert body['status'] == 'completed'
    assert len(body['routes']) >= 1
```

**Step 2: Run test to verify it fails**

Run: `cd apps/optimizer && pip install -r requirements.txt && pytest -q`
Expected: FAIL (stub returns empty routes).

**Step 3: Write minimal implementation**

```py
# main.py (core pattern)
@app.post('/optimize')
def optimize(req: OptimizeRequest):
    try:
        solution = solve_pdptw(req)
        return solution
    except Exception as e:
        traceback.print_exc()
        return {"jobId": req.jobId, "status": "failed", "routes": [], "unassigned": [], "error": str(e)}
```

```txt
# requirements.txt additions
pytest==8.2.0
httpx==0.27.0
```

**Step 4: Run test to verify it passes**

Run: `cd apps/optimizer && pytest -q`
Expected: PASS (health + success + infeasible reason).

**Step 5: Commit**

```bash
git add apps/optimizer/main.py apps/optimizer/requirements.txt apps/optimizer/tests
git commit -m "feat(optimizer): implement pdptw solver and pytest suite"
```

### Task 16: End-to-end API integration test (required flow)

**Files:**
- Create: `apps/api/test/optimize-flow.e2e-spec.ts`
- Modify: `apps/api/test/setup-e2e.ts`

**Step 1: Write the failing test**

```ts
it('login -> create task -> optimize -> status -> plan details', async () => {
  const login = await request(server).post('/api/auth/login').send({ email: 'dispatcher@example.com', password: 'Dispatch1234!' }).expect(201);
  const token = login.body.accessToken;
  const task = await request(server).post('/api/dispatcher/tasks').set('Authorization', `Bearer ${token}`).send(taskPayload).expect(201);
  const q = await request(server).post('/api/dispatcher/planning/optimize').set('Authorization', `Bearer ${token}`).send({ date: today, returnToDepot: false }).expect(201);
  // poll /status/:jobId until completed then assert /plans/:planId shape
});
```

**Step 2: Run test to verify it fails**

Run: `pnpm --filter api test:e2e -- optimize-flow.e2e-spec.ts`
Expected: FAIL (missing pieces until all modules are wired).

**Step 3: Write minimal implementation**

```ts
// setup-e2e.ts: mock optimizer HTTP call
jest.spyOn(axios, 'post').mockImplementation(async (url, body: any) => ({ data: fixtureFor(body.jobId) }) as any);
```

**Step 4: Run test to verify it passes**

Run: `pnpm --filter api test:e2e -- optimize-flow.e2e-spec.ts`
Expected: PASS within 15s polling timeout.

**Step 5: Commit**

```bash
git add apps/api/test/optimize-flow.e2e-spec.ts apps/api/test/setup-e2e.ts
git commit -m "test(api): add optimize flow integration test"
```

### Task 17: CI workflow and final verification checklist

**Files:**
- Create: `.github/workflows/ci.yml`
- Create: `dispatch-planner/BLOCKERS.md`
- Modify: `README.md` (only if command docs changed)

**Step 1: Write the failing CI workflow expectations**

```yaml
# .github/workflows/ci.yml outline
jobs:
  lint:
  typecheck:
  unit-tests:
  integration-tests:
  optimizer-tests:
```

**Step 2: Run local commands to verify current failures**

Run:
- `pnpm --filter api lint`
- `pnpm --filter api typecheck`
- `pnpm --filter api test`
- `pnpm --filter api test:e2e`
- `cd apps/optimizer && pytest -q`

Expected: Any failures identified and fixed before final commit.

**Step 3: Write minimal implementation**

```yaml
# ci.yml key commands
- pnpm install
- pnpm --filter api lint
- pnpm --filter api typecheck
- pnpm --filter api test
- pnpm --filter api prisma migrate deploy
- pnpm --filter api prisma db seed
- pnpm --filter api test:e2e
- cd apps/optimizer && pip install -r requirements.txt && pytest
```

```md
<!-- BLOCKERS.md -->
# BLOCKERS

None.
```

**Step 4: Run final verification to verify it passes**

Run:
```bash
docker compose up -d --build
pnpm install
pnpm --filter api prisma migrate deploy
pnpm --filter api prisma db seed
curl -f http://localhost:3000/health
curl -f http://localhost:3000/api/docs
curl -f http://localhost:8000/health
pnpm --filter api test
pnpm --filter api test:e2e
cd apps/optimizer && pytest -q
```
Expected: PASS for all commands.

**Step 5: Commit**

```bash
git add .github/workflows/ci.yml dispatch-planner/BLOCKERS.md README.md
git commit -m "ci: add backend quality gates and blockers file"
```

---

## Final PASS/FAIL Checklist Template

- [ ] docker compose up — all 4 services healthy
- [ ] GET /health → 200
- [ ] GET /api/docs → Swagger UI loads
- [ ] GET /optimizer/health → 200
- [ ] POST /api/auth/login (dispatcher creds) → returns tokens
- [ ] POST /api/auth/refresh → rotates tokens
- [ ] POST /api/dispatcher/tasks → creates task
- [ ] GET /api/dispatcher/tasks → returns paginated list
- [ ] POST /api/dispatcher/tasks/import (CSV) → imports rows
- [ ] GET /api/dispatcher/drivers → returns drivers
- [ ] GET /api/dispatcher/availability?date=today → returns all drivers
- [ ] POST /api/dispatcher/planning/optimize → returns jobId
- [ ] GET /api/dispatcher/planning/status/:jobId → returns status
- [ ] GET /api/dispatcher/planning/plans/:planId → returns routes + stops
- [ ] GET /api/admin/health → returns service statuses
- [ ] GET /api/geocode/search?q=Algiers → returns suggestions
- [ ] Unit tests: PASS
- [ ] Integration test: PASS
- [ ] optimizer pytest: PASS
- [ ] BLOCKERS.md: exists (even if empty)
