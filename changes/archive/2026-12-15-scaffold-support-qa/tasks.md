# Tasks — scaffold-support-qa

Change type: **non-API/UI**   # structural skeleton; stub routes are 501 placeholders, no behavioral API. Product behavior is build-support-qa-mvp (API/UI, full /tests). Greenfield rule: a RED that fails to boot is not evidence, so scaffold precedes the MVP /tests phase.

## Tasks

### 1. Backend skeleton + gates + contract dump — risk: normal, size: M
- [x] Create backend/ Python package with real layer modules (api, rag, retrieval, llm, store) as stubs + ports module (Searcher, ChatModel, Embedder, SessionStore, TraceStore, FeedbackStore, EventStore), FastAPI app factory (/health 200, /openapi.json, product routes POST /api/auth/login, POST /api/chat, GET /api/sessions/{id}, POST /api/feedback → 501 with request/response models), pyproject.toml (ruff+mypy+pytest), .importlinter layered contract, backend/Dockerfile; dump contracts/openapi.json from the stub app.
Acceptance: R1.S1, R1.S2, R4.S1 pass · Verify: `cd backend && (uv sync || pip install -e .[dev]) && cd .. && docker build -t qa-scaffold backend/ && docker rm -f qa-scaffold 2>/dev/null; docker run -d --name qa-scaffold -p 8000:8000 qa-scaffold && for i in $(seq 1 30); do curl -sf localhost:8000/health && break; sleep 1; done && curl -sf localhost:8000/openapi.json && docker rm -f qa-scaffold && cd backend && ruff check . && mypy . && pytest && lint-imports` · Depends: none · Files: backend/pyproject.toml, backend/src/taxdome_qa/main.py, backend/src/taxdome_qa/ports.py, backend/src/taxdome_qa/api/__init__.py, backend/src/taxdome_qa/rag/__init__.py, backend/src/taxdome_qa/retrieval/__init__.py, backend/src/taxdome_qa/llm/__init__.py, backend/src/taxdome_qa/store/__init__.py, backend/.importlinter, backend/Dockerfile, contracts/openapi.json · Req: R1, R4

### 2. Web skeleton + codegen + coupling — risk: normal, size: M
- [x] Create web/ React 19 + Vite + TS app with assistant-ui dependency, eslint+tsc+vitest config, dependency-cruiser config, openapi-typescript codegen producing web/src/api/generated/schema.ts from contracts/openapi.json, openapi-fetch client, stub App component + smoke test.
Acceptance: R3.S1, R4.S2 pass · Verify: `cd web && npm ci && npm run codegen && tsc --noEmit && eslint . && vitest run && npx depcruise src --config .dependency-cruiser.cjs` · Depends: 1 · Files: web/package.json, web/tsconfig.json, web/vite.config.ts, web/eslint.config.js, web/.dependency-cruiser.cjs, web/src/api/client.ts, web/src/api/generated/schema.ts, web/src/App.test.tsx · Req: R3, R4

### 3. CI + drift gate + deploy skeleton + D1 schema — risk: normal, size: M
- [x] scripts/gates.sh (all 11 gates + <60 s timing assertion + one negative smoke check per gate: inject violation, assert exit 1, revert), scripts/check-openapi-drift.sh (snapshot + schema.ts), .github/workflows/ci.yml (gates + docker build), gitleaks + hadolint config, deploy/wrangler.jsonc skeleton, deploy/migrations/0001_init.sql (full D1 schema per Data design).
Acceptance: R2.S1, R2.S2, R3.S2 pass · Verify: `bash scripts/gates.sh && bash scripts/check-openapi-drift.sh && hadolint backend/Dockerfile && gitleaks detect --no-git -c gitleaks.toml` · Depends: 1, 2 · Files: scripts/gates.sh, scripts/check-openapi-drift.sh, .github/workflows/ci.yml, gitleaks.toml, deploy/wrangler.jsonc, deploy/migrations/0001_init.sql · Req: R2, R3

### Checkpoint after tasks 1-3
- [x] gates green (11 gates + negative smokes) · stub boots in Docker, /health + /openapi.json + four 501 product routes · web compiles with generated types · drift gate catches stale snapshot/types · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance (lite: single checkpoint, single adversarial ship reviewer)

## Fix cycle 1 (Checkpoint 1)

### Fix C15 (cycle 1)
- [x] F1/C15 BLOCK: cost REAL float drift in 0001_init.sql → INTEGER micro-USD (D024) + backend/tests/test_schema_cost.py (RED/GREEN). Fix commit 54da3f9. Adversarial recheck (cycle2, --base cycle1) verdict PASS. Optional F2/F3/F4/F5 → docs/known-debt.md (not fixed in loop).

## Testing Strategy
Structural checks only (no product behavior): pytest smoke (app boots, /health 200, four product routes 501), vitest smoke (App renders), gate exit codes incl. one negative smoke per gate (inject lint/type/coupling/secret violation → exit 1 → revert), import-linter backend layer contract against real stub modules, dependency-cruiser web isolation, openapi-drift (snapshot + schema.ts), gates.sh <60 s timing. The stub app booting with enumerated routes is the precondition for the MVP /tests RED validity (501, not 404). No load test here (NFR load is the MVP change).

## Discovered Tasks
(empty until execution finds work the change did not cover)