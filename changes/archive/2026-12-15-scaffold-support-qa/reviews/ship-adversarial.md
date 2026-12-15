# Ship adversarial review — scaffold-support-qa (Phase 7, lite)

reviewedBy: adversarial (1 fresh context)
reviewed: 7d72199..HEAD (3edd254); source commits 355bb91, 7810503, 3917608, 54da3f9 + evidence
decisionLog: D001, D003, D005 (superseded by D014), D011, D013, D014, D018, D021, D024 read; every active row checked against the diff; D024 added by fix cycle 1, active
window: 2026-12-15, one pass, fresh context, read-only (no implementation run, no subagents, no file edited except this report)
recheckCondition: re-review any commit after 3edd254 that touches backend/src/, web/src/, scripts/, contracts/, deploy/migrations/ (any .sql), or rewrites reviews/gates-ship.log; that commit must append a fresh gates@<commit> entry. The MVP change supersedes this recheck.

## Method

- T1 judged from `changes/scaffold-support-qa/reviews/gates-ship.log` (gates@511c4c6, suite EXIT=0). `git diff --name-only 511c4c6..HEAD` lists only `reviews/gates-ship.log`. No source file changed after the gate commit. The log matches the reviewed source state. No gate was re-run.
- Source-exercised control evidence from `reviews/gates-checkpoint-1.log`: gates@3917608 backend route-wiring revert → pytest exit 1 (`assert 404 == 200`, `('/api/auth/login', 404)`); web heading revert → vitest exit 1. gates@54da3f9 RED control (cost INTEGER→REAL) → both schema tests fail (`('traces', 'REAL')`, `assert 'real' == 'integer'`), EXIT=1; GREEN 2 passed, EXIT=0. The ship log's 12 negative smokes inject violations into the real source files and revert them. The suite exercises the changed source.
- anti-slop `--prove` HOLD (exit 1) read by reasons: measurement_changed (greenfield baseline) + new finding function_clone_cluster ports.py = DEGRADE row C6 in docs/known-debt.md, not BLOCK. All-items table empty (no suppressed/symbol_removed item).
- C3/C4/C5 mechanical pre-filter: ran the plan-first `slop-grep.sh` on all 20 changed source/config files. One hit: `scripts/gates.sh:128` `# noqa: F401` inside the injected import-linter negative-smoke string. The injection is deliberate and `restore_file` reverts it. Justified. Manual grep for `any`/`as`/`!`/`cast()`/`Any`/`@ts-` in web/src (incl. generated schema.ts) → zero hits. mypy strict = true.
- S1 secret grep on the full diff (`AKIA|-----BEGIN|ghp_[A-Za-z0-9]{36}|xox|sk-|password=`) → no real credential. The gates.sh synthetic `ghp_` fixture is a fake negative-smoke token, removed after the smoke. `gates-checkpoint-1.log` secret-pattern count = 0.
- .context hygiene: `git status --porcelain | grep -F '.context'` exit 1; `git log --name-only | grep -F '.context'` exit 1; `git ls-files | grep -F '.context'` exit 1. Tracked `.context` mentions are rule text only ("never quote .context/"), outside this diff.
- OpenAPI probe (python3, read-only): contracts/openapi.json openapi 3.1.0; /health 200; four product routes with requestBody (login/chat/feedback) or parameters (sessions) and responses 200/422/501. web/src/api/generated/schema.ts carries the auto-generated header and the same four /api/ paths.
- C15 trigger scan on the diff: no retry/backoff, debounce, .sort, JSON.parse, await-in-loop, unbounded cache, fetch call, or multi-write transaction trigger in product code. Money trigger present (cost columns); companion present (INTEGER micro-USD, D024, test_schema_cost.py RED/GREEN). The utcnow() local-tz defect is adjudicated under C7/F2 (checkpoint cycle 2, accepted debt); no caller exists in this diff.
- Product-behavior grep on backend/src and web/src: only docstring references to the MVP. No JWT, middleware, HTTP client call, ingestion, eval or chat UI logic. assistant-ui is declared in web/package.json but not imported.
- Result-cell encoding (format fix): review-verdict.mjs fails ANY row whose Result starts with `finding` (required → BLOCK). Optional rows C6/C7/C12 therefore start with `finding`. Required rows S1/S5 carry accepted optional findings F4/F5; they start with `degrade`, which the tool classifies as optFinding (DEGRADE contribution, required check not failed). Computed verdict = DEGRADE = claimed verdict.
- All checks read-only: git diff/show/log/grep, file reads, slop-grep.sh, one python3 OpenAPI probe. No command exceeded 60 s. No search outside the repo (harness tooling read only to format this report and run `agents report`).

## Check table

| # | Subject | Req | State | Result |
|---|---------|-----|-------|--------|
| C1 | diff scope vs tasks 1-3, Fix C15, evidence/docs | required | evaluated | pass |
| C2 | acceptance criteria evidence in code | required | evaluated | pass |
| C3 | type escapes and suppressions | required | evaluated | pass |
| C4 | failure-path handling | required | evaluated | pass |
| C5 | committed junk | required | evaluated | pass |
| C6 | duplicates and function length | optional | evaluated | finding C6 — anti-slop function_clone_cluster backend/src/taxdome_qa/ports.py:18-47 (deficit 29.744); stub Protocol `...` bodies; accepted debt docs/known-debt.md C6; resolves MVP tasks 5/6/11 |
| C7 | naming truth | optional | evaluated | finding F2 — backend/src/taxdome_qa/ports.py:50 utcnow() returns local-tz time (line 52 datetime.now().astimezone()); name promises UTC; no caller in diff; accepted debt docs/known-debt.md C7; MVP tasks 5/11 |
| C8 | decision-log consistency | required | evaluated | pass |
| C9 | failure-path observability | optional | notApplicable | pass (notApplicable: no product failure paths; 501 is declared stub behavior) |
| C13 | stubs passed off as implementation | required | evaluated | pass |
| C10 | import cycles and forbidden paths | required if configured | evaluated | pass |
| C11 | reach-through imports | required if configured | evaluated | pass |
| C12 | semantic coupling | optional | evaluated | finding F3 — backend/src/taxdome_qa/api/__init__.py:70 FeedbackRequest.rating (ge=1, le=5) has no column in deploy/migrations/0001_init.sql:43 feedback table; accepted debt docs/known-debt.md C12; MVP task 11 |
| C15 | plausible nonsense triggers | required if triggered | evaluated | pass (money trigger: INTEGER micro-USD companion present, D024 + test_schema_cost.py RED/GREEN; F1 resolved by 54da3f9) |
| C16 | Invariants enforcement | required if present | notApplicable | pass (notApplicable: no Invariants entry in the delta) |
| S1 | secrets in diff | required | evaluated | degrade — finding F4 (optional, accepted): no secret in diff; gitleaks.toml:15 allowlists reviews/gates-checkpoint-1.log, a future blind spot; accepted debt docs/known-debt.md S1; MVP security/deploy task |
| S2 | injection sinks | required | evaluated | pass |
| S3 | endpoint permission and input validation | required | evaluated | pass |
| S4 | PII and credentials in logs | required | evaluated | pass |
| S5 | dependency pinning and CVE check | required | evaluated | degrade — finding F5 (optional, accepted): uv.lock + package-lock.json pin dev/CI; backend/Dockerfile:11 pip install ignores uv.lock; no CVE audit; mutable base tag Dockerfile:1; actions major tags ci.yml:12,16; accepted debt docs/known-debt.md S5; MVP task 13 |
| S6 | file and network surfaces | required | notApplicable | pass (notApplicable: no upload, path or product network surface; CI downloads pinned tool versions over HTTPS) |
| T1 | gate log green, commit match, source exercised | required | evaluated | pass |
| T2 | testing-strategy coverage | required | evaluated | pass |
| T3 | assertion level | required | evaluated | pass |
| T4 | spec edge cases | required | evaluated | pass |
| T5 | test integrity (non-API/UI, plain T5) | required | evaluated | pass |
| T6 | fixture independence | optional | evaluated | pass |
| T7 | load budget exercised | optional | notApplicable | pass (notApplicable: spec defers load to MVP) |
| T8 | pre-implementation RED | required if risk: high | notApplicable | pass (notApplicable: tasks 1-3 risk: normal; fix RED control present anyway) |
| W1 | UI applicability | required | evaluated | pass (web/ is a static stub; W2-W6 notApplicable) |
| W2 | measurand | required if applicable | notApplicable | pass (notApplicable: stub UI, no product route) |
| W3 | measurement triple | required if applicable | notApplicable | pass (notApplicable: stub UI, no performance claim) |
| W4 | critical-path dependencies | required if applicable | notApplicable | pass (notApplicable: stub UI; assistant-ui declared, not imported) |
| W5 | forced reflow | optional | notApplicable | pass (notApplicable: no touched UI logic) |
| W6 | a11y regressions | required if applicable | notApplicable | pass (notApplicable: stub markup is one heading and one paragraph; heading role asserted) |
| X1 | R1.S1/S2 stub boots, four product routes 501 with models | required | evaluated | pass |
| X2 | R2.S1/S2 eleven gates, negative smokes, <60 s, CI wiring | required | evaluated | pass |
| X3 | R3.S1/S2 codegen, drift catches stale snapshot AND schema.ts | required | evaluated | pass |
| X4 | R4.S1/S2 import-linter on real modules, web isolation | required | evaluated | pass |
| X5 | D1 schema six tables, created_at, cost INTEGER micro-USD (D024) | required | evaluated | pass |
| X6 | .context hygiene | required | evaluated | pass |
| X7 | no product behavior leaked | required | evaluated | pass |
| X8 | 3/3 tasks done with evidence | required | evaluated | pass |

verdict: DEGRADE

All required checks pass on their own criteria. No required check failed or was notRun. The DEGRADE comes from optional findings C6, F2, F3, F4, F5. The brief accepts F2-F5 + C6 as DEGRADE. Each is recorded in docs/known-debt.md with an MVP trigger. F1 (C15, the checkpoint BLOCK) is resolved by 54da3f9. S1/S5 rows use the `degrade` lead so the tool counts the accepted findings without failing the required checks (see Method).

## Findings (optional, accepted DEGRADE)

### C6 — anti-slop clone cluster (optional)

anti-slop `--prove` reports function_clone_cluster in backend/src/taxdome_qa/ports.py:18-47 (deficit 29.744). The stub Protocol method bodies share `...` placeholders. This is report-only. It resolves when the MVP implements real adapter bodies. Recorded docs/known-debt.md C6. Trigger: MVP tasks 5/6/11.

### F2 — C7, naming lie (optional)

backend/src/taxdome_qa/ports.py:50 defines `utcnow()`. Line 52 returns `datetime.now().astimezone()`. That is local-tz aware time, not UTC. The name promises UTC. No caller exists in this diff. The D1 `created_at` defaults store UTC `Z` strings (0001_init.sql). A local offset from this helper mixes TEXT formats and breaks ordering. Recorded docs/known-debt.md C7. Trigger: MVP tasks 5/11 (stores). Fix: `datetime.now(timezone.utc)`.

### F3 — C12, contract/schema gap (optional)

backend/src/taxdome_qa/api/__init__.py:70 declares `FeedbackRequest.rating` (`ge=1, le=5`). deploy/migrations/0001_init.sql:43 `feedback` has no `rating` column. The contract accepts a field the owned schema cannot store. Recorded docs/known-debt.md C12. Trigger: MVP task 11 (feedback). Reconcile rating vs the MVP feedback shape; add the column in 0002+ or remove the field; record the choice in the decision log.

### F4 — S1, secret-gate blind spot (optional)

gitleaks.toml:15 allowlists `^changes/.*/reviews/gates-checkpoint-1\.log$`. The secrets gate skips that committed file. The log holds no secret now (secret-pattern count 0). A secret pasted into that log later would pass the gate. Recorded docs/known-debt.md S1. Trigger: MVP security/deploy task. Remove the allowlist; redact log content at write time.

### F5 — S5, pinning and CVE audit (optional)

No gate runs a CVE audit (no pip-audit, no npm audit). backend/Dockerfile:1 uses the mutable tag `python:3.12-slim`. .github/workflows/ci.yml:12,16 pin actions to major tags v4/v5. The gate/CI path pins versions via backend/uv.lock (102 packages, fastapi 0.168.1) and web/package-lock.json (npm ci). Additional detail this pass: backend/Dockerfile:8-11 copies pyproject.toml only and runs `pip install .`. It ignores uv.lock. The image resolves fastapi>=0.115 and uvicorn>=0.32 at build time. The checkpoint build happened to resolve fastapi 0.168.1 (same as the lock); a later rebuild can drift. The scaffold is not deployed (non-goal); the image is a stub boot check. Recorded docs/known-debt.md S5; extend that row with the uv.lock bypass (this report cannot edit it). Trigger: MVP task 13 (deploy). Add audits; pin the base image by digest; copy uv.lock into the image and install from it.

## Verified claims (evidence pointers)

- X1 (R1.S1/S2): backend/src/taxdome_qa/main.py app factory; api/__init__.py declares /health 200 and four product routes raising HTTPException 501 with request/response models. backend/tests/test_smoke.py asserts /health 200 `{"status":"ok"}`, OpenAPI 3.1, all four paths with requestBody/parameters and 200/501 responses, and 501 for each route. gates-checkpoint-1.log gates@355bb91 records the Docker boot: `{"status":"ok"}`, `{"openapi":"3.1.0",...}`, `POST /api/auth/login -> 501`, `POST /api/chat -> 501`, `GET /api/sessions/s1 -> 501`, `POST /api/feedback -> 501`. contracts/openapi.json declares all four paths with responses 200/422/501.
- X2 (R2.S1/S2): scripts/gates.sh runs exactly eleven gates (ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks, hadolint), one negative smoke per gate (inject, expect non-zero, revert; drift gets two), and exits 1 if elapsed >= 60. gates-ship.log: twelve `negative smoke ok` lines, `gate suite ok: 11 gates + negative smokes in 6s (<60s)`, EXIT=0. tsc and dependency-cruiser smokes exit 2 (their native failure codes); run_expect_fail asserts non-zero and CI fails. .github/workflows/ci.yml runs `bash scripts/gates.sh` plus a docker job that boots the stub, polls /health 30×1 s, and asserts /api/chat 501.
- X3 (R3.S1/S2): web/package.json `codegen` → web/src/api/generated/schema.ts (426 lines, auto-generated header, four /api/ paths). scripts/check-openapi-drift.sh regenerates the snapshot from the app and schema.ts from the snapshot, then `cmp`s each. Two separate negative smokes mutate each file and exit 1 (gates-ship.log: two `openapi-drift (exit 1)` lines).
- X4 (R4.S1/S2): backend/.importlinter layers api → rag → retrieval → llm → store; gate log shows import-linter pass on real modules and the injected `from taxdome_qa.api import router` into store fails (exit 1). web/.dependency-cruiser.cjs forbids `^src` → `backend/` (error) and unresolvable imports; the injected backend import exits 2.
- X5 (D024): deploy/migrations/0001_init.sql defines six tables (sessions, turns, traces, spans, feedback, query_events), each with created_at TEXT NOT NULL DEFAULT strftime Z; traces.cost (line 28) and query_events.cost (line 58) are `INTEGER NOT NULL DEFAULT 0` with the micro-USD unit comment; 12 indexes; FKs and UNIQUE(session_id, seq). backend/tests/test_schema_cost.py asserts INTEGER/NOT NULL/default 0 and exact `typeof(SUM(cost)) == 'integer'`, total 1600000 < 75000000. RED/GREEN control in gates-checkpoint-1.log gates@54da3f9.
- X6 (.context): the three hygiene greps exit 1; tracked `.context` strings are rule text only.
- X7 (no product behavior): routes raise 501; layer modules are docstring stubs; no auth middleware, ingestion, RAG, eval or chat UI logic in the diff; assistant-ui not imported.
- X8 (3/3 tasks): tasks.md tasks 1-3, checkpoint and Fix C15 are `[x]`; each Verify command has a matching gates@ entry (355bb91, 7810503, 3917608, 54da3f9) and the ship suite at 511c4c6.

## Decision-log rows checked

- D001 active: dedicated submission repo; .context git-ignored. Holds.
- D003 active: gate suite <60 s asserted in gates.sh; boot ≤60 s via the CI 30×1 s poll. Holds.
- D005 superseded by D014: no Basic Auth in the diff. Holds.
- D011 active: no ingestion in the scaffold (non-goal). Holds.
- D013 active: deploy/wrangler.jsonc skeleton (database_id placeholder), D1 schema, no deploy wiring. Holds.
- D014 active: login stub model {password, agent_name} → {token, expires_at}; no auth logic (MVP). Holds.
- D018 active: FastAPI-generated committed snapshot, openapi-typescript codegen, CI drift gate. Holds.
- D021 active: monorepo ports/adapters, eleven gates, OpenAPI truth. Holds.
- D024 active: cost INTEGER micro-USD; fix 54da3f9 implements it; row exists and is active. Holds.
- C8 bundleRow: fix-stop-1.md names D024 (active). No `bundleRow: missing` claim. No contradiction.

children closed: n/a (no subagents spawned)
