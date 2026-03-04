# Dispatch Planner

### Prerequisites
- Node.js 20+
- pnpm 9+ (`npm i -g pnpm`)
- Docker + Docker Compose

### Quickstart
```bash
cp .env.example .env
docker compose up -d
# Wait for all services healthy (~30s)
docker compose ps

# Run migrations + seed (from host; use localhost:5433 for Postgres)
pnpm install
DATABASE_URL="postgresql://dispatch:dispatch@localhost:5433/dispatch_dev" pnpm --filter api exec prisma migrate deploy
DATABASE_URL="postgresql://dispatch:dispatch@localhost:5433/dispatch_dev" pnpm --filter api exec prisma db seed
```

### Verify
```bash
curl http://localhost:3000/health
curl http://localhost:3000/api/docs   # Swagger UI
curl http://localhost:8000/health
```

Expected: all three return 200.
