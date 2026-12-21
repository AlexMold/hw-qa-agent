# Fix stop report — scaffold-support-qa, checkpoint 1, fix cycle 1

status: fix done, gates green, stopped at report checkpoint

## Finding fixed (required)

- **F1 / C15** — `deploy/migrations/0001_init.sql`: `traces.cost` and `query_events.cost` changed from `REAL NOT NULL DEFAULT 0` to `INTEGER NOT NULL DEFAULT 0` with an inline comment naming the unit (`micro-USD (USD x 1e6); $75 cap = 75000000 units`), per decision D024. Edited 0001 in place (never deployed, scaffold only). No 0002 added.
- Optional findings (C7/F2, C12/F3, S1/F4, S5/F5) were NOT touched.

## Test RED/GREEN evidence

New test: `backend/tests/test_schema_cost.py`
- `test_cost_columns_are_integer_micro_usd` — asserts both `cost` columns are `INTEGER`, `NOT NULL`, default `0` via `PRAGMA table_info`.
- `test_cost_aggregate_is_exact` — executes 0001 into an in-memory SQLite DB, inserts integer micro-USD values, asserts `SUM(cost)` is integer and equals `1600000` (and is below `75000000` = $75 cap).

RED control (temp copy of migration with `cost` reverted to `REAL`, then restored):
```
FAILED tests/test_schema_cost.py::test_cost_columns_are_integer_micro_usd - AssertionError: ('traces', 'REAL')
FAILED tests/test_schema_cost.py::test_cost_aggregate_is_exact - AssertionError: assert 'real' == 'integer'
2 failed in 0.02s
EXIT=1
```
GREEN after fix:
```
tests/test_schema_cost.py ..                                             [100%]
2 passed in 0.00s
EXIT=0
```

## Gate summary

`bash scripts/gates.sh` SOLO on commit `1fee793`: 11 gates + negative smokes green in 7s (<60s), pytest 5 passed (3 smoke + 2 new schema cost tests), EXIT=0. Appended to `changes/scaffold-support-qa/reviews/gates-checkpoint-1.log` under `gates@1fee793`.

## Files changed

- `deploy/migrations/0001_init.sql`
- `backend/tests/test_schema_cost.py` (new)
- `changes/scaffold-support-qa/reviews/gates-checkpoint-1.log` (appended entry)
- `changes/scaffold-support-qa/reviews/fix-stop-1.md` (this report)

## Hygiene

- `git status --porcelain | grep -F '.context'` printed nothing before commit.
- Tasks checkboxes, specs, decision-log, known-debt and proposal untouched by this fix.

children closed: n/a (no subagents spawned)
