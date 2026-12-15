# Spec critic pass 1 — scaffold-support-qa

reviewed: proposal.md, tasks.md, specs/scaffold/spec.md, docs/decision-log.md (active rows) | reviewedBy: spec-critic | window: 2026-12-15 13:08-13:15 UTC | pass: 1 | method: read-only artifact review; no gates run; no file edited but this report

Severity summary: high F1, F2, F3, F4. Medium F5, F6, F7. Low F8, F9, F10.

## Checks (A1-A8)

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | R1-R4 | evaluated | FINDING F5 |
| A2 | dependency order | tasks 1-3 | evaluated | PASS |
| A3 | Testing Strategy gap | R2.S2, R3.S2, R4.S2 | evaluated | FINDING F1 |
| A4 | vague acceptance | R1.S1, R2.S1 | evaluated | FINDING F6, F8 |
| A5 | decision conflict | D003 | evaluated | FINDING F7 |
| A6 | scope leak | tasks 1-3 | evaluated | PASS |
| A7 | refusal space | - | notApplicable | - |
| A8 | invariant gap | - | notApplicable | - |

A2: task 2 consumes contracts/openapi.json from task 1; task 3 consumes both. Depends matches the data flow.
A5: the only conflict is D003 (F7). D001, D011, D013, D014, D016, D018 are honored. D005 is superseded by D014 and binds nothing.
A6: every task carries Req and Files inside the Approach scope. The inverse gap (declared scope with no task) is F3.
A7: no parser, normalizer or permission heuristic exists in this change. The drift script compares JSON for equality.
A8: no Invariants section and no money, aggregate, permission or state-machine change.

## Spec-hole classes (all looked for)

| Class | State | Result |
|---|---|---|
| missing requirement | evaluated | FINDING F7 (gate-suite NFR), F2 (route surface) |
| ambiguous SHALL | evaluated | FINDING F2, F8 |
| untestable scenario | evaluated | FINDING F5, F6 |
| missing unhappy path | evaluated | FINDING F1 |
| storage without Data design | evaluated | FINDING F4 |
| contract gap between tasks | evaluated | FINDING F3, F9, F10 |
| invariant without guard or failing test | evaluated | PASS - no invariant claim exists |
| task drifting into a non-goal | evaluated | PASS - tasks stay structural; the migration is schema-only; wrangler.jsonc is a skeleton |

## Guess scenarios (user confirms, critic flags)

| Scenario | State | Result |
|---|---|---|
| R1.S1 | evaluated | FINDING F6 - a reasonable user times the boot, not the image build |
| R1.S2 | evaluated | FINDING F2 - a reasonable user expects the full product surface, not one example route |
| R2.S1 | evaluated | FINDING F8 - a reasonable user reads "every gate" as all eleven gates |
| R2.S2 | evaluated | content reasonable; the verification gap is F1 |

## Findings

### F1 — A3 evaluated — FINDING (high)

The Testing Strategy plans clean-path runs only. Three scenarios demand a failure: R2.S2, R3.S2, R4.S2. No Verify command introduces a violation. A gate that always exits 0 passes every listed check. The CI half of R2.S2 also has no check before the first push.

Where: changes/scaffold-support-qa/tasks.md:13, tasks.md:17, tasks.md:23; specs/scaffold/spec.md:21, spec.md:32, spec.md:43.

Condition: the implementer wires a gate incorrectly; acceptance still reports pass.

Fix: add one negative smoke check per gate: introduce a violation, assert exit 1, revert.

### F2 — spec-hole evaluated — FINDING (high)

R1.S2 names one example route: POST /api/chat. The change never enumerates the product routes. Task 1 dumps contracts/openapi.json from the stub app. R1.S1 checks only that the document is valid OpenAPI 3.1. A snapshot with /health alone passes. The Goal states the MVP locks behavioral tests against this app. A missing route returns 404, not the 501 that R1.S2 promises. D014 names POST /api/auth/login; no task declares it. The guess scenario under-specifies the surface a reasonable user expects.

Where: specs/scaffold/spec.md:8, spec.md:11; tasks.md:8-9; proposal.md:5 (Goal).

Condition: the stub declares only /health; the MVP /tests phase hits 404 and the contract snapshot carries no product types.

Fix: enumerate the stub routes and models in task 1; assert the snapshot contains them.

### F3 — spec-hole evaluated — FINDING (high)

R4.S1 names the layers api, rag, retrieval, llm, store and ingest. Task 1 creates only main.py and ports.py. No task creates a rag module or an ingest package. The Approach declares ingest/ and eval/ CLI packages; no task creates them and no requirement covers them. The import-linter contract references modules that do not exist. The contract then passes vacuously or fails on a missing module.

Where: specs/scaffold/spec.md:41; proposal.md:28, proposal.md:32; tasks.md:9.

Condition: lint-imports runs against the Files list of task 1; the layered contract has no real modules to judge.

Fix: list every layer module in task 1 Files, or cut ingest/eval/rag from this change and record the cut.

### F4 — spec-hole evaluated — FINDING (high)

Task 3 writes deploy/migrations/0001_init.sql with six tables. The delta has no Data design: no columns, keys or constraints. The Clarifications data row says the schema is defined and cites D013. D013 names five tables; D016 names sessions and turns. The table spans appears in no decision. The data row also claims an index-artifact layout; no artifact in this change defines it.

Where: tasks.md:16; proposal.md:17; docs/decision-log.md:17 (D013), decision-log.md:20 (D016).

Condition: the implementer invents six table schemas with no reviewable design; the MVP builds on an unreviewed contract.

Fix: add a Data design section for the six tables, or move the migration to the MVP change.

### F5 — A1 evaluated — FINDING (medium)

Task 1 Verify runs ruff, mypy, pytest and lint-imports with no install step. A clean checkout has no FastAPI, no pytest and no import-linter. Task 2 runs npm ci; task 1 has no equivalent. The Verify also starts a detached container and never removes it. A second run fails on port 8000. The fixed sleep 3 replaces a readiness check.

Where: tasks.md:9.

Condition: the reviewer or CI runs Verify on a fresh checkout or runs it twice.

Fix: add the dependency install, a readiness poll and docker rm -f to task 1 Verify.

### F6 — A4 evaluated — FINDING (medium)

R1.S1 requires the two GET responses within 60 s. The WHEN includes docker build. A cold build with dependency installation routinely exceeds 60 s. D013 sets the 60 s limit for container cold start, not for a build. The Verify measures no time at all. A reasonable user times the boot, not the build.

Where: specs/scaffold/spec.md:7-8; tasks.md:9; docs/decision-log.md:17 (D013).

Condition: a cold-cache build takes minutes; the scenario fails although the app boots in seconds.

Fix: state the 60 s window as boot after image build; add a timing check.

### F7 — A5 evaluated — FINDING (medium, D003)

The Clarifications non-functional row sets a gate-suite budget below 60 s. No requirement or scenario carries this number. gates.sh has no timing assertion. D003 requires a verification method for every estimable NFR.

Where: proposal.md:20; docs/decision-log.md:7 (D003); tasks.md:16-17.

Condition: the gate suite grows past 60 s; no check reports it.

Fix: add a scenario with a timing check in gates.sh, or move the NFR to the MVP with a reason.

### F8 — A4 evaluated — FINDING (low)

Task 3 says gates.sh runs every gate. The Approach lists eleven gates. R2.S1 lists eight; it omits import-linter, dependency-cruiser and openapi-drift. Task 3 Verify runs the drift script separately. The reader cannot tell which gates gates.sh contains.

Where: tasks.md:16-17; specs/scaffold/spec.md:19; proposal.md:28.

Condition: the implementer builds gates.sh from R2.S1 and drops the coupling and drift gates.

Fix: enumerate the gates.sh contents in R2.S1 and in task 3.

### F9 — spec-hole evaluated — FINDING (low)

The Approach places the Dockerfile in deploy/. Task 1 creates backend/Dockerfile. Task 3 runs hadolint on backend/Dockerfile. The two locations conflict.

Where: proposal.md:28; tasks.md:9, tasks.md:17.

Fix: correct the Approach to backend/Dockerfile.

### F10 — spec-hole evaluated — FINDING (low)

The Notes state the generated TS types are committed. Task 2 Files omits web/src/api/generated/schema.ts. R3.S2 compares only contracts/openapi.json. A stale committed schema.ts passes every gate.

Where: proposal.md:42; tasks.md:13; specs/scaffold/spec.md:32-34.

Condition: the snapshot is regenerated but schema.ts is not; tsc passes on the stale types.

Fix: add schema.ts to task 2 Files and extend the drift gate to the codegen output.

## Stop

One pass complete. A recheck names only the failing IDs given.