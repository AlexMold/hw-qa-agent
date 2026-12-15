Repo: /workspace/taxdome-help-qa. Change: changes/scaffold-support-qa/ (approved 2026-12-15). You are ONE fresh Implementer for Checkpoint 1 = tasks 1, 2, 3 of changes/scaffold-support-qa/tasks.md, in that order.

Read first: changes/scaffold-support-qa/proposal.md, tasks.md, specs/scaffold/spec.md, docs/decision-log.md (active rows D001-D023), AGENTS.md. State lives on disk: tasks.md text, proposal.md, delta specs, docs/decision-log.md. Do not rely on chat history; do not rewrite the proposal's Approach or Decisions; do not edit specs/ or docs/decision-log.md.

HARD RULE (AGENTS.md): `.context/` is local-only and git-ignored. NEVER copy, quote, cite or link `.context/` content into any tracked file, commit message, code comment or doc. Never `git add -f` a `.context` path. Before every commit run: `git status --porcelain | grep -F '.context'` (must print nothing).

The Coordinator owns every worker launch, every gate check and every `[x]` mark:
- You MUST NOT spawn reviewers, Fix-Implementers or any other subagent.
- You MUST NOT mark tasks `[x]`.
- This is a non-API/UI change: no test-lock.json, no locked files. Inline risk:high TDD is not required here (all three tasks are risk: normal), but each task ships its tests from the Testing Strategy.

Work the tasks in order; say which task you start. Build the monorepo skeleton exactly as tasks.md + the delta specify:
- Task 1: backend/ Python 3.12 FastAPI stub app — layer modules api/rag/retrieval/llm/store as stubs + ports.py interfaces (Searcher, ChatModel, Embedder, SessionStore, TraceStore, FeedbackStore, EventStore); /health 200, /openapi.json, and the four product routes POST /api/auth/login, POST /api/chat, GET /api/sessions/{id}, POST /api/feedback returning 501 WITH Pydantic request/response models so the OpenAPI snapshot declares them; pyproject.toml (ruff+mypy+pytest config), .importlinter layered contract (api → rag → retrieval/llm/store), backend/Dockerfile; dump contracts/openapi.json from the stub app.
- Task 2: web/ React 19 + Vite + TS + assistant-ui dependency, eslint+tsc+vitest config, dependency-cruiser config (web must not import backend), openapi-typescript codegen → web/src/api/generated/schema.ts (COMMITTED), openapi-fetch client, stub App + smoke test.
- Task 3: scripts/gates.sh (all 11 gates: ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks, hadolint + <60s timing assertion + one negative smoke per gate: inject violation, assert exit 1, revert), scripts/check-openapi-drift.sh (compares committed snapshot AND schema.ts vs regenerated), .github/workflows/ci.yml, gitleaks.toml, deploy/wrangler.jsonc skeleton, deploy/migrations/0001_init.sql (full D1 schema per proposal Data design: sessions, turns, traces, spans, feedback, query_events with created_at, PK/FK, indexes).

After each task: implement it plus its tests, run its Verify command, and append the PASTED output to changes/scaffold-support-qa/reviews/gates-checkpoint-1.log under a `gates@<commit>: <commands run>` header. Under each pasted command write its exit code on its own line `EXIT=<code>` (use `cmd; echo "EXIT=$?"`). Counts/failures are pasted from output, never retyped. A correction is a new entry, never an edit. The log must show the changed source files were actually exercised (coverage paths naming them, or a control check that fails when the change is reverted).

Commit in small honest steps with EXPLICIT paths only — never `git add -A`, never `git add changes/<id>/`, never `git commit -am`. Generated TS types (web/src/api/generated/schema.ts) and contracts/openapi.json ARE committed (the drift gate needs a committed baseline). Build dist/ is git-ignored. The repo already has commit 7d72199 (design artifacts); you add the skeleton on top.

Run the gate suite in bash (no LLM tokens): the 11 gates plus `anti-slop /workspace/taxdome-help-qa` (findings are DEGRADE rows, report-only). Docker build + npm ci may exceed 60s — that is fine for the Implementer (your deadline is 20m); poll readiness rather than fixed sleeps, and `docker rm -f` the test container before/after.

Do not perform any work not listed in the change (no RAG, no auth logic, no real ingestion, no eval, no real chat UI, no Cloudflare deploy — those are build-support-qa-mvp). An unlisted task is a Discovered Task: stop, append it under `## Discovered Tasks` in tasks.md, tell the Coordinator what and why, wait for approval.

Stop and report at: a Discovered Task needing approval, a secret in the diff, an irreversible operation, a fix needing work outside the change, or the last task of the Checkpoint done. Say which, and what you need.

Write the stop report to changes/scaffold-support-qa/reviews/build-stop-1.md (status, tasks done, gate summary, any Discovered Task / blocker, files changed), then run `agents report`. The report ends with `children closed: n/a (no subagents spawned)`.