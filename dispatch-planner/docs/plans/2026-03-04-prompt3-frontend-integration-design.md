# Prompt 3 Design — Frontend Integration Layer + MVP Endpoints

## Scope
Surgically align API responses/contracts with frontend expectations without refactoring existing working flows.

## Approaches Considered
1. **Controller-by-controller manual wrapping**
   - Pros: low framework impact.
   - Cons: duplicated envelope code and easy drift.
2. **Global envelope interceptor + global exception filter (recommended)**
   - Pros: one place for success/error contracts; minimal endpoint edits.
   - Cons: requires careful passthrough for already-wrapped responses.
3. **Adapter gateway layer**
   - Pros: strict FE contract isolation.
   - Cons: overkill for MVP and adds maintenance.

## Recommendation
Use approach 2 with targeted endpoint additions and minimal schema extension exactly as requested.

## Design
- Add `TransformResponseInterceptor` globally to wrap success responses.
- Replace current validation-only filter with a global `HttpExceptionFilter` mapping required error codes.
- Add required auth endpoints/response shape changes and 501 stubs.
- Add Prisma fields/models exactly listed (User extra fields, Stop fields/status enum extension, Plan.publishedAt, StopEvent).
- Implement dispatcher endpoints:
  - publish plan
  - stop status updates + StopEvent + downstream ETA recalculation
  - monitor
  - reports + csv export
- Add driver app 501 endpoints under `/api/driver/*`.
- Extend admin with users CRUD + constraints.
- Add throttling policy and response headers.
- Verify service-time propagation and departure/arrival behavior from optimizer data path.

## Testing/Verification
- Keep existing tests passing.
- Add/adjust focused tests where needed.
- Validate migration, compose health, and endpoint-level contract checks.

## Assumptions
- User unavailable for clarifications; using pragmatic reports schema with keys: `period/startDate/endDate/kpis/dailySummary/driverPerformance/unassignedAnalysis`.
