# Adversarial review — scaffold-support-qa, checkpoint 1 (tasks 1-3)

reviewedBy: adversarial (1 fresh context)
reviewed: 06ce925..66eabce
decisionLog: D001-D023 read; active rows checked against the diff: D008, D009, D011, D012, D013, D014, D016, D017, D018, D020, D021, D022, D023
window: 2026-12-15, one pass, fresh context
recheckCondition: re-review any commit after 66eabce that touches deploy/migrations/0001_init.sql cost storage, backend/src/taxdome_qa/ports.py, or any file under backend/, web/, scripts/, contracts/, deploy/; that commit must append a fresh gates@<commit> entry to reviews/gates-checkpoint-1.log

## Method

- T1 judged from `changes/scaffold-support-qa/reviews/gates-checkpoint-1.log` (last entry gates@66eabce, GATE_LOG: PASS) per the review brief. No gate was re-run.
- `scripts/slop-grep.sh` does not exist in the repo. Manual grep replaced the C3/C4 pre-filter (commands under F2 and in the Method evidence below).
- All other checks ran read-only: `git diff/show/grep`, file reads, and one `python3` timezone probe (output pasted under F2).
- No subagents or reviewers were spawned.
- C3/C4 manual grep evidence: `grep -nE 'type: ignore|# noqa|cast\(|Any|except:|except Exception' backend/... ` exit 1 (no match); `grep -nE ': any|as [A-Z]|@ts-expect-error|@ts-nocheck|eslint-disable|\.catch\(' web/src/...` exit 1 (no match). `grep -c any web/src/api/generated/schema.ts` = 0.
- .context hygiene evidence: `git status --porcelain | grep -F '.context'` exit 1; `git log --name-oneline | grep -i context` exit 1; `git ls-files | grep -i context` exit 1; the diff adds no `.context` reference (only npm package names contain "context"). Untracked worktree residue: `changes/scaffold-support-qa/reviews/adversarial-checkpoint-1-prompt.md` only.

## Check table

| # | Subject | Req | State | Result |
|---|---------|-----|-------|--------|
| C1 | diff scope vs tasks and Discovered Tasks | required | evaluated | pass |
| C2 | acceptance criteria evidence in code | required | evaluated | pass |
| C3 | type escapes and suppressions | required | evaluated | pass |
| C4 | failure-path handling | required | evaluated | pass |
| C5 | committed junk | required | evaluated | pass |
| C6 | duplicates and function length | optional | evaluated | pass |
| C7 | naming truth | optional | evaluated | pass, F2 |
| C8 | decision-log consistency | required | evaluated | pass |
| C9 | failure-path observability | optional | notApplicable | pass (notApplicable: no failure paths; 501 stubs are declared behavior) |
| C13 | stubs passed off as implementation | required | evaluated | pass |
| C10 | import cycles and forbidden paths | required if configured | evaluated | pass |
| C11 | reach-through imports | required if configured | evaluated | pass |
| C12 | semantic coupling | optional | evaluated | pass, F3 |
| C15 | plausible nonsense triggers | required if triggered | evaluated | fail, F1 |
| C16 | Invariants enforcement | required if present | notApplicable | pass (notApplicable: no Invariants entries in the delta) |
| S1 | secrets in diff | required | evaluated | pass, F4 |
| S2 | injection sinks | required | evaluated | pass |
| S3 | endpoint permission checks | required | evaluated | pass |
| S4 | PII and credentials in logs | required | notApplicable | pass (notApplicable: no log statements in the diff) |
| S5 | dependency pinning and CVE check | required | evaluated | pass, F5 |
| S6 | file and network surfaces | required | notApplicable | pass (notApplicable: no upload, path or network surface) |
| T1 | gate log green and commit match | required | evaluated | pass |
| T2 | testing-strategy coverage | required | evaluated | pass |
| T3 | assertion level | required | evaluated | pass |
| T4 | spec edge cases | required | evaluated | pass |
| T5 | test integrity | required | evaluated | pass |
| T6 | fixture independence | optional | evaluated | pass |
| T7 | load budget exercised | optional | notApplicable | pass (notApplicable: spec defers load tests to the MVP change) |
| T8 | pre-implementation RED | required if risk: high | notApplicable | pass (notApplicable: tasks 1-3 are risk: normal) |
| W1 | UI applicability | required | evaluated | pass (web/ is a static stub; W2-W6 notApplicable) |
| W2 | measurand | required if applicable | notApplicable | pass (notApplicable: stub UI, no route) |
| W3 | measurement triple | required if applicable | notApplicable | pass (notApplicable: stub UI, no route) |
| W4 | critical-path dependencies | required if applicable | notApplicable | pass (notApplicable: stub UI, no route) |
| W5 | forced reflow | optional | notApplicable | pass (notApplicable: no touched UI logic) |
| W6 | a11y regressions | required if applicable | notApplicable | pass (notApplicable: stub markup is one heading and one paragraph) |
| X1 | R1.S2: four product routes 501 and contract models | required | evaluated | pass |
| X2 | R3.S2: drift gate catches stale openapi.json and stale schema.ts | required | evaluated | pass |
| X3 | R4.S1: import-linter on real stub modules | required | evaluated | pass |
| X4 | R2.S1/S2: eleven gates, negative smokes, timing, CI wiring | required | evaluated | pass |
| X5 | D1 schema vs proposal Data design | required | evaluated | pass |
| X6 | .context hygiene | required | evaluated | pass |
| X7 | no product behavior leaked | required | evaluated | pass |

verdict: BLOCK

## Findings

### F1 — C15, required if triggered, fail

deploy/migrations/0001_init.sql lines 28 and 58 declare `cost REAL NOT NULL DEFAULT 0` in `traces` and `query_events`.

- D020 reads `SUM(query_events.cost)` month-to-date for the hard spend cap. D008 sets that cap at ≤$75.
- REAL is IEEE 754 float. Float sums drift. The C15 companion demands integer cents or a decimal type.
- The diff contains neither the companion nor a one-line named limit. The SQL comments name retention and lookup indexes only.
- This change owns migration 0001. The MVP change adds 0002+ only. The float type baked in here reaches the cap arithmetic later.
- Fix: store cost as INTEGER micro-cents, or add a one-line named limit that states the drift bound and the cap tolerance.

### F2 — C7, optional

backend/src/taxdome_qa/ports.py:50 defines `utcnow()`. Line 52 returns `datetime.now().astimezone()`.

- That expression returns local-timezone aware time. The UTC wall clock differs when the host timezone is not UTC.
- Probe (command `TZ=America/New_York python3 -c ...`): `2026-12-15T10:17:29-05:00` from `utcnow()`; true UTC `2026-12-15T15:17:29+00:00`. Same instant, different wall clock and offset.
- The D1 `created_at` defaults store UTC strings with `Z` (`strftime('%Y-%m-%dT%H:%M:%fZ','now')`). `isoformat()` from this helper emits a local offset. TEXT comparisons then mix formats.
- No caller exists in this diff. The MVP stores will call it.
- Fix: return `datetime.now(timezone.utc)`.

### F3 — C12, optional

backend/src/taxdome_qa/api/__init__.py:70 declares `FeedbackRequest.rating` (`Field(default=None, ge=1, le=5)`).

- deploy/migrations/0001_init.sql `feedback` has no `rating` column.
- The contract accepts a field that the owned schema cannot store. The proposal Data design omits rating too, so the gap spans two approved artifacts.
- Fix: add the column in 0002+ or remove `rating` from the contract. Record the choice in the decision log.

### F4 — S1, optional

gitleaks.toml:15 allowlists `^changes/.*/reviews/gates-checkpoint-1\.log$`.

- The secrets gate does not scan this committed evidence file. A secret pasted into that log would pass the gate.
- Fix: remove the entry. Redact log content at write time instead.

### F5 — S5, optional

- No gate runs a CVE audit. The suite has no `pip-audit` and no `npm audit`.
- backend/Dockerfile:1 uses the mutable tag `python:3.12-slim`, not a digest.
- .github/workflows/ci.yml pins actions to major tags `v4` and `v5`, not commit hashes.
- The pinned lockfile versions (uv.lock, web/package-lock.json, gitleaks 8.24.3, hadolint v2.12.0) have no CVE known to this reviewer.
- Fix: add audits in the MVP change with a new decision-log row. Pin the base image by digest.

## Verified claims (evidence pointers)

- R1.S1/R1.S2: `backend/tests/test_smoke.py` asserts 200 for `/health`, 501 for all four product routes, and the OpenAPI declaration (requestBody, parameters, 200/501 responses). Gate log entry gates@dc727f0 shows the Docker boot and `POST /api/auth/login -> 501`, `POST /api/chat -> 501`, `GET /api/sessions/s1 -> 501`, `POST /api/feedback -> 501`. `contracts/openapi.json` declares all four paths with requestBody and responses 200/422/501.
- R2.S1/R2.S2: `scripts/gates.sh` runs exactly the eleven gates, one negative smoke per gate (inject, expect exit 1, revert), and the elapsed-time check `>= 60` exits 1. Gate log gates@66eabce: `gate suite ok: 11 gates + negative smokes in 7s (<60s)`, twelve `negative smoke ok` lines. `.github/workflows/ci.yml` runs `bash scripts/gates.sh` plus a docker job that boots the stub and asserts `/api/chat` 501.
- R3.S1/R3.S2: `web/package.json` script `codegen` → `web/src/api/generated/schema.ts` (426 lines, all four paths). `scripts/check-openapi-drift.sh` regenerates both the snapshot from the app and `schema.ts` from the snapshot, then `cmp`s each. Two separate negative smokes mutate each file and exit 1.
- R4.S1/R4.S2: `backend/.importlinter` declares layers `taxdome_qa.api` → `rag` → `retrieval` → `llm` → `store`; import-linter analyzed 8 real files (gate log), and the injected `from taxdome_qa.api import router` into `store` fails the gate. `web/.dependency-cruiser.cjs` forbids `^src` → `backend/`; the injected backend import exits non-zero.
- D1 schema: six tables match the proposal Data design column by column; `spans.created_at` present; 12 indexes (six `created_at`, three `session_id`, two `trace_id`, one `question_hash`); PK and FK constraints as specified.
- No product behavior: routes raise 501; no auth middleware, no ingestion, no RAG logic, no chat UI logic in the diff.
- Control checks in the gate log (route wiring revert → pytest exit 1; heading revert → vitest exit 1) prove the suite exercises the changed source files.

## Recommendation

1. Fix F1 in one commit: INTEGER micro-cents for `cost`, or a one-line named limit in the migration. Fix F2 and F3 in the same commit if cheap.
2. The implementer runs `bash scripts/gates.sh` SOLO and appends the output as a new `gates@<commit>` entry to `reviews/gates-checkpoint-1.log`.
3. One focused adversarial re-review of the fix commit. A second full pass is not needed unless the fix touches more than the SQL typing and the ports clock.
