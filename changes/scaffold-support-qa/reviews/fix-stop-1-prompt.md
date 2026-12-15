Repo: /workspace/taxdome-help-qa. Change: changes/scaffold-support-qa/ (approved). You are ONE fresh Fix-Implementer for Checkpoint 1, fix cycle 1. Findings by check ID — fix ONLY the required BLOCK below; the optional findings (C7/F2, C12/F3, S1/F4, S5/F5) are recorded in docs/known-debt.md and MUST NOT be fixed in this cycle (no bundling).

REQUIRED FINDING F1 (check C15, required if triggered — fail):
deploy/migrations/0001_init.sql declares `cost REAL NOT NULL DEFAULT 0` in `traces` and `query_events`. D020 sets the spend cap = SUM(query_events.cost) month-to-date, D008 cap ≤$75. REAL is IEEE-754 float; float sums drift. C15 demands integer cents/decimal or a named limit. Decision D024 (active): store cost as INTEGER micro-USD (USD × 1e6) for exact arithmetic.

Fix (decision D024):
- Change `cost` in BOTH `traces` and `query_events` from `REAL NOT NULL DEFAULT 0` to `INTEGER NOT NULL DEFAULT 0`, with a one-line SQL comment stating the unit: micro-USD (USD × 1e6); $75 cap = 75000000 units.
- This migration has NEVER been applied to a deployed D1 (scaffold only, no deploy yet), so editing 0001 in place is correct and within the change — do NOT create 0002 for this.
- Ship a test that FAILS without the fix (RED/GREEN, same cycle): a schema test asserting both cost columns are INTEGER (fails with REAL), plus an exact-aggregate test (insert micro-USD integer values into a temp SQLite db from 0001, SUM is exact, no float drift). Put it in backend/tests/ or a migration test file the gate suite runs.

Read first: changes/scaffold-support-qa/proposal.md (Data design), tasks.md, specs/scaffold/spec.md, docs/decision-log.md (D008, D020, D024 active), deploy/migrations/0001_init.sql, the review changes/scaffold-support-qa/reviews/adversarial-checkpoint-1.md (F1). State lives on disk; do not rely on chat history.

BANS (Coordinator owns these): you MUST NOT spawn subagents; MUST NOT mark tasks [x]; MUST NOT edit specs/, docs/decision-log.md, docs/known-debt.md, or the proposal's Approach/Decisions. Do not fix the optional findings. Do not perform work outside this finding (anything else = Discovered Task: stop, append to tasks.md ## Discovered Tasks, report, wait).

HARD RULE: `.context/` is local-only. Never copy/quote it into any tracked file or commit. Before committing: `git status --porcelain | grep -F '.context'` must print nothing.

After the fix: run `bash scripts/gates.sh` SOLO (plus your new test), and APPEND a new entry to changes/scaffold-support-qa/reviews/gates-checkpoint-1.log with header `gates@<commit>: <commands>` at LINE START (no `## ` prefix — gate-log-check parses ^gates@<sha>). Under each command paste its output and `EXIT=<code>` on its own line. Include a red@<commit> line is NOT required (this fix is not risk: high), but show the new test fails on the pre-fix schema (control: revert cost to REAL in a temp copy, assert the type test fails) and passes after. Commit with EXPLICIT paths only (never git add -A / changes/<id>/ / commit -am).

Stop and report at: the fix done + gates green, a Discovered Task, a secret in the diff, or an irreversible operation. Write the stop report to changes/scaffold-support-qa/reviews/fix-stop-1.md (status, finding fixed, test RED/GREEN evidence, gate summary, files changed), then run `agents report`. Report ends with `children closed: n/a (no subagents spawned)`.