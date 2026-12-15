# Scaffold the TaxDome Help Q&A project skeleton

Approved: 2026-12-15

## Goal
Create a bootable monorepo skeleton — folder structure, static/type/test/coupling gates, module ports, a stub FastAPI app, the OpenAPI contract with frontend codegen, Docker and CI — so `build-support-qa-mvp` can lock behavioral tests against a running app.

## Non-goals
- No product behavior: no RAG, no auth logic, no real ingestion, no eval, no real chat UI → `build-support-qa-mvp`.
- No Cloudflare deployment yet (wrangler.jsonc is a skeleton; deploy is the MVP platform task).
- No UI polish; the web app is a stub that compiles and passes gates.
- No separate auth microservice (D014: middleware + minter inside the API).

## Clarifications
| Category | Status | Source | Note |
|---|---|---|---|
| scope | clear | user | Structure + gates + contracts + module skeletons only (D018 iteration order). |
| behavior | n/a | - | No product behavior; stub routes return 501. Behavioral requirements live in the MVP change. |
| data | clear | D013 | D1 schema defined (Data design below); index-artifact layout is the MVP change. |
| interface | clear | D018 | OpenAPI 3.1 FastAPI-generated, committed snapshot, `openapi-typescript` codegen, CI drift gate. |
| errors | clear | code | Gates fail CI on lint/type/test/coupling/drift/secret violations; exit codes are the gate. |
| non-functional | clear | user | Local gate suite runs <60 s; CI green required before any reviewer. |
| integrations | n/a | - | No external calls in scaffold (Workers AI / D1 / Playwright are MVP). |
| terminology | clear | user | Module names fixed here; domain model named in the MVP proposal. |

## Context
Greenfield repo: Q1–Q13, A-01..A-11, D001–D018 written; no application code, no commits yet. Deadline 2026-12-16 afternoon; 6–7 h continuous budget. Plan-first greenfield rule: a RED that fails to boot is not evidence, so scaffolding is a prior non-UI change before the MVP's `/tests` phase. `.context/` is local-only and must never be quoted into tracked files.

## Approach
Monorepo: `backend/` (Python 3.12, FastAPI, uv/pip) with layer modules api/rag/retrieval/llm/store, `web/` (React 19 + Vite + TS + assistant-ui), `contracts/openapi.json` (committed snapshot), `deploy/` (wrangler.jsonc skeleton, D1 migrations), `backend/Dockerfile`, `.github/workflows/ci.yml`. `ingest/` and `eval/` CLI packages are created in the MVP change, not here. Ports & adapters: retrieval/llm/store ports declared in the backend; adapters stubbed. Coupling gates: import-linter (backend layers api → rag → retrieval/llm/store), dependency-cruiser (web must not import backend; only generated API types). Eleven static gates: ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks, hadolint.
Rejected: Nx/Turborepo (overkill for one service); hand-written openapi.yaml as source of truth (duplicates FastAPI Pydantic truth); separate auth service (D014).

## Data design
D1 schema owned by this change (`deploy/migrations/0001_init.sql`; the MVP change adds `0002+` only): `sessions`(id PK, agent_id, created_at, last_active_at, turn_count), `turns`(id PK, session_id FK→sessions, seq, question_sanitized, answer, trace_id, created_at), `traces`(trace_id PK, session_id FK, agent_id, outcome, total_ms, cost, created_at), `spans`(id PK, trace_id FK→traces, name, start_ms, duration_ms, attrs_json, status, created_at), `feedback`(id PK, trace_id FK, session_id FK, comment_sanitized, created_at), `query_events`(id PK, question_hash, topics, abstained, top_score, cited_urls, cost, latency_ms, created_at). Indexes on `created_at` (retention) and `session_id`/`trace_id` (lookups). Schema-only migration; no data logic in this change.

## Decisions
- Module layout = ports/adapters with layered import contract (api → rag → retrieval/llm/store ports; ingest independent; web only via generated types) → minimal coupling, enforced by gates not convention.
- Gate set = ruff, mypy, pytest, eslint, tsc, vitest, import-linter, dependency-cruiser, openapi-drift, gitleaks, hadolint → every NFR claim gets a runnable check (D003).
- OpenAPI truth = FastAPI auto-generated, committed `contracts/openapi.json`, frontend types generated from it, CI drift gate → one source of truth, codegen on the front (D018).

## Pre-mortem
- fails because the scaffold drifts into product behavior and eats the 6–7 h budget → Non-goals + task acceptance limited to structural checks.
- fails because gates are installed but not wired into CI, so the MVP builds on red → task 3 CI workflow runs every gate; Verify command is the local gate script.
- fails because the stub app does not boot, so MVP `/tests` RED is invalid → task 1 Verify boots the app and curls /health + /openapi.json.

## Notes
Lite track expected (non-API/UI, 3 tasks, no risk: high, no Invariants). Class rationale: the stub app boots but exposes no behavioral API; all product behavior is in `build-support-qa-mvp` (API/UI, full `/tests`). `.context/` never quoted. Generated TS types are committed (drift gate needs a committed baseline); build `dist/` is ignored.
## Annotations
- self-check A1: 3 tasks, each with a Verify command + scenario acceptance — measurable.
- self-check A2: Depends forward (2→1, 3→1,2) — OK.
- self-check A3: Testing Strategy = structural gate exit codes + smoke tests; every task has a check — OK.
- self-check A4: scenarios have observable THENs (exit codes, HTTP status, generated file) — OK.
- self-check A5: no conflict with active rows; D013/D014/D018 honored.
- self-check A6: tasks touch only backend/web/contracts/deploy/scripts/CI — no scope leak.
- self-check A7: n/a — stub only, no parser/normalizer/heuristic in this change.
- self-check A8: n/a — no Invariants (lite track).
- mechanical: decision-log Source column + known-debt header fixed pre-approval (gate hygiene, ledger-check PASS). assumptions.md "Known limits" cites D011 for the shared-credential limit; correct ref is D005/D014 — fix as docs-trivial in this change.
- named limit (class): scaffold is non-API/UI by the greenfield rule (stub boots, no behavioral API); all product behavior + /tests live in build-support-qa-mvp.
- pass1: 10 findings, requirements (spec-critic F1–F10: negative gate smokes, enumerated stub routes, real layer modules, D1 Data design, install/readiness Verify, boot-not-build 60 s, gate-suite timing check, 11-gate enumeration, Dockerfile path, schema.ts drift).
- revision 1: all F1–F10 addressed — delta R1.S1/R1.S2/R2.S1/R3.S2/R4.S1 rewritten, tasks 1–3 Verify/Files fixed, proposal Data design (6 tables + spans.created_at + FK/indexes) and Approach (backend/Dockerfile, ingest/eval→MVP, 11 gates) added. spec-lint PASS.
- pass2: 0 findings, mechanical — spec-critic PASS, F1–F10 resolved, no regression. Ready for the human gate.
