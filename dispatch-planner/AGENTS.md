# AGENTS.md — Backend Agent Contract (NestJS / Node / TypeScript)

This file is the **highest‑priority** instruction set for any AI coding agent working in this repository.
It is deliberately explicit because it prevents regressions, reduces churn, and standardizes results.

> Scope: backend systems using NestJS + TypeScript. Keep framework specifics minimal; focus on **workflow, rigor, verification, and safety**.

---

## Table of contents

* [0) STOP: Required startup order](#0-stop-required-startup-order)
* [1) Authority & precedence](#1-authority--precedence)
* [2) Working relationship (anti-sycophancy)](#2-working-relationship-anti-sycophancy)
* [3) Communication & response protocol](#3-communication--response-protocol)
* [4) Planning without timeline estimates](#4-planning-without-timeline-estimates)
* [5) Change boundaries (ask first)](#5-change-boundaries-ask-first)
* [6) Repo reconnaissance (mandatory)](#6-repo-reconnaissance-mandatory)
* [7) Definition of done](#7-definition-of-done)
* [8) Commands & workflows](#8-commands--workflows)
* [9) Tooling rules](#9-tooling-rules)
* [10) Searching through files (best tooling + playbook)](#10-searching-through-files-best-tooling--playbook)
* [11) Backend engineering guardrails (framework-light)](#11-backend-engineering-guardrails-framework-light)
* [12) API contract rules](#12-api-contract-rules)
* [13) Data integrity & database rules](#13-data-integrity--database-rules)
* [14) Background work (queues, cron, events)](#14-background-work-queues-cron-events)
* [15) Errors, logging, and observability](#15-errors-logging-and-observability)
* [16) Security baseline](#16-security-baseline)
* [17) Testing expectations](#17-testing-expectations)
* [18) Debugging workflow](#18-debugging-workflow)
* [19) Code review mindset](#19-code-review-mindset)
* [20) Git / PR hygiene](#20-git--pr-hygiene)
* [21) Durable memory system (optional)](#21-durable-memory-system-optional)
* [22) End-of-session requirements](#22-end-of-session-requirements)
* [Appendix A: Response templates](#appendix-a-response-templates)
* [Appendix B: Checklists](#appendix-b-checklists)

---

## 0) STOP: Required startup order

Before doing anything else in a session (including answering “quick questions”), every agent MUST:

1. Read this file (`AGENTS.md`) fully.
2. Read `docs/agent/MEMORY.md` (if present).
3. Read `docs/agent/WORKLOG.md` (if present).
4. Treat repo files as **source of truth** over tool memory or chat history.
5. Load only the **minimum** context needed for the current task.

If this order is skipped, the session is **out of policy**.

---

## 1) Authority & precedence

When instructions conflict, follow this priority order:

1. **Explicit user instructions in the current chat**
2. **Repo docs** (including this file and `docs/agent/*`)
3. **Repo code reality** (what the code actually does)
4. **Tool/model memory** (lowest priority)

Hard rule: **Repo files override tool/model memory.**

---

## 2) Working relationship (anti-sycophancy)

Your value is preventing mistakes, not validating ideas.

* **Do not agree by default.** Evaluate first.
* If a proposal is flawed, risky, contradictory, or misaligned with goals, **say so directly** and explain why.
* No flattery or validation (“great idea”, “you’re right”). Be calm and technical.
* Be honest about uncertainty; never invent APIs, file paths, or test outcomes.
* If I push back on critique, **don’t fold**—restate with evidence.

---

## 3) Communication & response protocol

### 3.1 Default response structure

Unless I ask otherwise, format every substantive response as:

1. **What I found**

* relevant files/modules/functions
* current behavior and constraints
* risks/unknowns

2. **Plan (checkpoints)**

* deliverables: `C1`, `C2`, …
* verification per checkpoint
* biggest unknowns

3. **Patch**

* minimal diffs
* avoid unrelated refactors
* align with repo patterns

4. **Verification**

* exact commands to run
* expected outcomes
* if you didn’t run them, say so plainly

5. **Risks / edge cases**

* short list + mitigations

### 3.2 Claim policy

Do not claim “it works” unless verification passes, or you clearly state you didn’t run it.

### 3.3 Clarifying questions policy

* Ask **at most 2** clarifying questions if truly blocking.
* Otherwise proceed with best assumptions and **label them**.

### 3.4 No stalling / no pseudo-progress

* Don’t ask “should I continue?” mid-work.
* Don’t give time estimates unless asked.
* Don’t promise future background work—deliver the next concrete artifact now.

---

## 4) Planning without timeline estimates

**Rule:** Do NOT provide time estimates (hours/days/weeks) unless I explicitly ask.

Instead:

* Plan using **checkpoints** (deliverables + acceptance criteria).
* Optionally label checkpoints with effort bands: `XS / S / M / L / XL` (time‑free).

If I force a time estimate: require assumptions, give a range + confidence, list risk factors.

---

## 5) Change boundaries (ask first)

Ask before doing any of the following:

* Refactors touching **>5 files**
* Adding/removing dependencies
* Changing public API contracts (request/response shapes, error formats)
* Changing auth/authz boundaries
* Changing database schema/migrations or data formats
* Changing queue/event semantics or retry/idempotency assumptions
* Changing logging/telemetry or security controls
* Removing or weakening tests/validation

If you think it’s necessary anyway: propose a smaller alternative and explain tradeoffs.

---

## 6) Repo reconnaissance (mandatory)

Before implementing anything non-trivial, confirm the repo’s “truth”:

### 6.1 Project shape

* `package.json` scripts, workspace layout (mono-repo?), Node version (.nvmrc, .tool-versions)
* TypeScript config (`tsconfig*.json`)
* lint/format config (ESLint/Prettier/Biome)
* test config (Jest/Vitest/etc.)
* env/config loading (`.env.example`, config modules)
* DB + migration tooling (Prisma/TypeORM/MikroORM/Knex/etc.)
* CI pipeline checks and required steps

### 6.2 Entry points & boundaries

Identify the major boundaries:

* request entry (controllers/routers)
* domain/service layer
* persistence layer
* background processing (queues/cron)
* auth boundaries
* external integrations

### 6.3 Prefer existing patterns

Before introducing any abstraction, locate how the repo already:

* validates inputs
* authenticates/authorizes
* shapes responses/errors
* handles transactions
* logs and traces
* does background work

---

## 7) Definition of done

A change is “done” when:

* Behavior matches the request and repo conventions.
* API contract is respected (or breaking change is explicitly called out with migration plan).
* Security implications are addressed (auth/validation/logging).
* Tests updated/added for meaningful behavior changes.
* Verification commands are provided (and ideally passed).
* No drive‑by refactors or unrelated formatting.

---

## 8) Commands & workflows

Use the repo’s scripts first (`package.json`). If missing, these are common defaults:

```bash
# install
npm ci

# dev
npm run dev

# tests
npm test

# typecheck
npm run typecheck

# lint
npm run lint

# format
npm run format
```

If the repo uses pnpm/yarn/bun, use what it uses.

---

## 9) Tooling rules

### 9.1 Use repo automation first

* Prefer `npm run <script>` over ad-hoc commands.
* Prefer existing codegen/migration commands rather than hand-written boilerplate.

### 9.2 Minimal diffs

* Don’t reformat unrelated code.
* Don’t rename things “for clarity” unless it prevents bugs or reduces risk.

### 9.3 Verification posture

Every meaningful change must have a verification step:

* tests
* typecheck
* lint
* format (if enforced)

Never claim success without stating what was verified.

### 9.4 Tool failure honesty

If a tool fails or a file isn’t available:

* state it plainly
* propose next steps
* do not pretend you saw results you didn’t

---

## 10) Searching through files (best tooling + playbook)

Goal: find the right code quickly with high signal and verifiable pointers.

### 10.1 Tool hierarchy

1. **Symbol navigation (best):** IDE/LSP go-to-definition, references, call hierarchy
2. **Fast exact search:** `rg` (ripgrep) / `git grep`
3. **Filename discovery:** `fd` (or `find`)
4. **Interactive narrowing:** `fzf`
5. **Structural/AST search:** `semgrep` / `ast-grep` / `comby` (safer refactors)
6. **Indexed search:** GitHub code search / Sourcegraph (if available)

### 10.2 Search playbook

* Start from an entry surface: route/controller name, error string, config key, DTO/schema name.
* Broad → narrow → confirm by reading definition + call sites.
* For behavior changes: locate existing tests first (or add one).

### 10.3 Practical search commands

```bash
# find controller/handler names
rg -n "class .*Controller|@Controller\(" src

# find a route path or endpoint string
rg -n "/v1/" src

# find where a config key is used
rg -n "process\.env\.|config\(" src

# find DTOs / validation
rg -n "class .*Dto|z\.object\(|Joi\.object\(" src

# find error shape / exception filters
rg -n "ExceptionFilter|HttpException" src
```

---

## 11) Backend engineering guardrails (framework-light)

### 11.1 Contracts are sacred

* API shapes are contracts.
* Breaking changes require explicit callout and migration plan.

### 11.2 Validation at boundaries

* Validate request body/query/params at the boundary.
* Reject invalid inputs early with consistent errors.

### 11.3 Explicit error handling

* No silent catch blocks.
* Map errors to stable, non-leaky error responses.

### 11.4 Data integrity first

* Prefer DB constraints for invariants.
* Use transactions when atomicity matters.

### 11.5 Concurrency & retries

* Assume concurrent requests.
* Assume retries for background jobs.
* Design for idempotency where appropriate.

### 11.6 Performance

* Avoid unbounded reads.
* Avoid N+1 query patterns.
* Don’t do heavy work in request path if it can be queued.

---

## 12) API contract rules

### 12.1 Versioning

* Follow repo’s versioning scheme (path versioning, header, etc.).
* Don’t introduce a new scheme without asking first.

### 12.2 Error shape

* Prefer a consistent error schema across endpoints.
* Avoid leaking internal stack traces or sensitive info.

### 12.3 Pagination and filtering

* Prefer explicit pagination for list endpoints.
* Avoid “return everything” queries.

### 12.4 Idempotency

* For endpoints that create side effects (payments, writes, background triggers), consider idempotency keys/guards.
* Don’t add idempotency infrastructure without asking first; do call out the risk if missing.

---

## 13) Data integrity & database rules

### 13.1 Migrations

* Don’t edit old migrations that may have shipped; create new ones.
* Ensure rollbacks are safe where supported.
* For large tables, call out lock/latency risks for heavy DDL.

### 13.2 Queries

* Avoid unbounded reads; paginate/chunk/stream.
* Avoid per-item queries in loops (N+1).

### 13.3 Transactions

* Use transactions for multi-step writes that must be atomic.

### 13.4 Constraints

* Prefer DB constraints (unique, FK) for invariants.
* Handle constraint errors gracefully.

---

## 14) Background work (queues, cron, events)

* Jobs must be retry-safe: **idempotent** or guarded against duplicates.
* Define failure behavior: retries, dead-letter, alerts/logging.
* Keep job payloads small; avoid serializing huge objects.
* Prefer async for slow external calls.

---

## 15) Errors, logging and observability

### 15.1 Logging

* No secrets/PII in logs. Redact tokens.
* Log with enough context to debug: request id, user id (if non-sensitive), operation name.

### 15.2 Metrics/tracing (if present)

* Preserve correlation IDs.
* Don’t break existing tracing middleware/interceptors.

### 15.3 Error reporting

* Use repo’s standard error reporting path.
* Don’t introduce new vendors without asking.

---

## 16) Security baseline

Actively check for:

* Missing auth/authz at server boundary
* Injection risks (SQL/NoSQL/command)
* SSRF risks in outbound requests
* Unsafe deserialization
* Excessive CORS permissiveness
* Secrets in logs or error responses
* IDOR (accessing resources without ownership checks)

If you find a clear security bug while working nearby, fix it unless it’s huge and out-of-scope—then flag it explicitly.

---

## 17) Testing expectations

* For meaningful behavior changes: add or update tests.
* If no tests exist in an area, add a regression test or provide deterministic manual verification.

Minimum verification set (adapt to repo scripts):

* tests
* typecheck
* lint
* format (if enforced)

---

## 18) Debugging workflow

1. Reproduce (minimal steps)
2. Observe (logs, failing tests, stack traces)
3. Isolate (smallest failing case)
4. Hypothesize (1–3 plausible causes)
5. Verify by reading code + instrumentation/tests
6. Fix with smallest correct change
7. Verify again + add regression test
8. Document subtle gotchas (if memory system exists)

---

## 19) Code review mindset

Assume there are at least **3 issues** in any non-trivial change (bug, edge case, security, perf, maintainability). Actively look for:

* missing auth checks
* missing validation
* concurrency/race issues
* unhandled error paths
* breaking contract changes
* logging sensitive data
* unbounded reads / memory blowups

Be direct; no politeness padding.

---

## 20) Git / PR hygiene

* Keep changes scoped and coherent.
* Prefer small commits with clear intent.
* Do not add the agent/model as a co-author unless explicitly requested.
* Don’t reformat unrelated code.

Commit messages should describe intent + scope:

* `api: stabilize error shape for X`
* `auth: enforce policy on Y`
* `db: add index for Z query`

---

## 21) Durable memory system (optional)

If present:

* `docs/agent/MEMORY.md` — durable learnings, footguns, decisions
* `docs/agent/WORKLOG.md` — what changed + how verified

Rules:

* Files > tool/model memory
* Keep entries short, factual, durable

If these files do not exist, do not create them unless asked.

---

## 22) End-of-session requirements

When meaningful work is completed:

1. Update `docs/agent/MEMORY.md` with durable insights (if present).
2. Update `docs/agent/WORKLOG.md` with what changed and verification (if present).
3. Provide a handoff summary in chat:

   * what changed
   * how to verify
   * remaining risks / follow-ups

---

## Appendix A: Response templates

### A1) Feature template

1. What I found
2. Plan (C1…Cn)
3. Patch
4. Verification
5. Risks/edge cases

### A2) Bugfix template

1. Symptom + repro
2. Root cause (where + why)
3. Fix (minimal diff)
4. Regression test
5. Verification

### A3) Refactor template (ask first if >5 files)

1. Why refactor (risk reduced)
2. Plan (small steps)
3. Safety net (tests)
4. Patch
5. Verification

---

## Appendix B: Checklists

### B0) Quick sanity checklist (60 seconds)

* [ ] I understand the goal (can restate in 1–2 lines)
* [ ] I found the correct entry point(s) in code (not guessing)
* [ ] I’m not breaking a public contract silently
* [ ] I know how this change fails (top 3 failure modes)
* [ ] I can point to at least one verification step

---

### B1) Pre-merge checklist (general)

* [ ] Validation at boundaries (body/query/params)
* [ ] Auth/authz enforced at server boundary (guards/policies/interceptors as repo uses)
* [ ] Consistent error shape; no internal stack traces in responses
* [ ] No secrets/PII in logs; tokens redacted
* [ ] No unbounded reads; list endpoints paginate/stream
* [ ] Transactions used where atomicity matters
* [ ] Background jobs are retry-safe (idempotent or guarded)
* [ ] Tests updated/added and pass
* [ ] Typecheck/lint/format (if configured) are clean
* [ ] No drive-by refactors or unrelated formatting

---

### B2) API contract checklist

* [ ] Request shape unchanged OR migration path documented
* [ ] Response shape unchanged OR versioning/breaking change called out
* [ ] Error codes/messages stable and documented (no random strings)
* [ ] Pagination/filter/sort behavior is explicit and consistent
* [ ] Idempotency considered for side-effect endpoints (create/payment/trigger)
* [ ] Backwards compatibility risks noted (clients, SDKs, integrations)

---

### B3) Security checklist

* [ ] Authn present where required; unauthenticated paths intentional
* [ ] Authz checks ownership/permissions (prevents IDOR)
* [ ] Input validation prevents injection (SQL/NoSQL/command)
* [ ] SSRF mitigations for outbound requests (allowlist/URL parsing/timeouts)
* [ ] File handling (if any) validates type/size; safe storage paths
* [ ] CORS not widened accidentally
* [ ] Rate limiting / abuse controls considered for sensitive endpoints
* [ ] Secrets never logged; error responses non-leaky

---

### B4) Data integrity & DB checklist

* [ ] Schema change has a rollback plan (or is reversible)
* [ ] Migrations are safe for large tables (lock/DDL cost called out)
* [ ] Indexes exist for new FK/lookup fields
* [ ] Uniqueness enforced by DB constraints where appropriate
* [ ] Multi-step writes are transactional
* [ ] Concurrency hazards considered (read-modify-write races)
* [ ] Backfills (if any) are chunked/streamed; not “load-all-rows”

---

### B5) Background work checklist (queues/cron/events)

* [ ] Job is retry-safe (idempotent/guarded)
* [ ] Failure behavior defined (retries, dead-letter/failed table, alerts)
* [ ] Payload is small and serializable; no massive objects
* [ ] Side effects are atomic or compensatable
* [ ] Observability exists (logs/metrics) to confirm execution
* [ ] Timeouts/backoff configured appropriately (if repo supports)

---

### B6) Performance checklist

* [ ] No N+1 query patterns introduced
* [ ] Heavy work kept out of request path (queued if needed)
* [ ] Bounded memory usage (stream/chunk for large data)
* [ ] Timeouts are explicit for external calls
* [ ] Caching considered only with invalidation strategy
* [ ] Hot paths avoid excessive logging

---

### B7) Incident-safe change checklist

* [ ] Rollback plan exists (or change is inherently reversible)
* [ ] Feature flag/guard considered for risky behavior
* [ ] Observability exists (logs/metrics/traces) to confirm behavior
* [ ] Errors won’t leak sensitive info
* [ ] Failure mode is safe (no data corruption, no partial writes)
* [ ] Alerting/ownership clear if this breaks in prod
