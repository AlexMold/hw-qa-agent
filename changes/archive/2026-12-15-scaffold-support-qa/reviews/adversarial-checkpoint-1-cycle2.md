# Adversarial recheck — scaffold-support-qa, checkpoint 1, fix cycle 1 (cycle 2)

reviewedBy: adversarial (1 fresh context)
reviewed: 1fee793 (fix diff); regression scan 66eabce..d3c40ed
cycle: 2/3
decisionLog: D008, D020, D024 read; all three active
recheckCondition: re-review any commit after d3c40ed that touches deploy/migrations/ (any .sql), backend/tests/, or rewrites an entry in changes/scaffold-support-qa/reviews/gates-checkpoint-1.log. The checkpoint 2 review supersedes this recheck.

## Method

- Scope per the brief: finding F1 (check C15) and a regression scan of the fix diff. Settled optional findings F2, F3, F4, F5 stay out of scope.
- Read: `git show 1fee793`, `git diff 66eabce..HEAD --stat`, deploy/migrations/0001_init.sql, backend/tests/test_schema_cost.py, docs/decision-log.md (D008, D020, D024), docs/known-debt.md, changes/scaffold-support-qa/reviews/gates-checkpoint-1.log (gates@1fee793 and gates@6659b9b entries), changes/scaffold-support-qa/reviews/fix-stop-1.md, changes/scaffold-support-qa/reviews/adversarial-checkpoint-1.md (F1).
- T1 judged from the gate log. The gates@1fee793 entry matches the reviewed commit. No gate was re-run. Review is read-only.
- C3/C4/C5 mechanical grep on backend/tests/test_schema_cost.py: `grep -nE 'type: ignore|# noqa|cast\(|Any|except:|except Exception|TODO|FIXME|print\('` exit 1 (no match).
- No subagents were spawned.

## Check table

| # | Subject | Req | State | Result |
|---|---------|-----|-------|--------|
| C15 | plausible nonsense triggers in the fix diff | required if triggered | evaluated | pass — F1 resolved |
| C1 | fix diff scope vs the finding fix | required | evaluated | pass |
| C3 | type escapes and suppressions in the new test | required | evaluated | pass |
| C4 | failure-path handling in the new test | required | evaluated | pass |
| C5 | committed junk | required | evaluated | pass |
| C8 | decision-log consistency (D008, D020, D024) | required | evaluated | pass |
| C13 | stubs passed off as implementation | required | evaluated | pass |
| C16 | Invariants enforcement | required if present | notApplicable | pass (notApplicable: no Invariants entries in the delta; lite track, proposal.md:47) |
| S1 | secrets in the fix diff | required | evaluated | pass |
| T1 | gate log green and commit match | required | evaluated | pass — gates@1fee793 |
| T2 | new behavior covered by a test | required | evaluated | pass |
| T3 | assertion level | required | evaluated | pass |
| T4 | edge cases | required | evaluated | pass |
| T5 | test integrity (non-API/UI, plain T5) | required | evaluated | pass |
| T8 | pre-implementation RED | required if risk: high | notApplicable | pass (notApplicable: fix is risk: normal; RED control present anyway) |
| X1 | both cost columns INTEGER micro-USD with unit comment | required | evaluated | pass |
| X2 | RED/GREEN evidence in stop report and gate log | required | evaluated | pass |
| X3 | spend-cap SUM is exact integer arithmetic | required | evaluated | pass |
| X4 | regression scan of the fix diff and follow-up commits | required | evaluated | pass |

verdict: PASS

## F1 resolution (C15, required if triggered)

- deploy/migrations/0001_init.sql:28 and :58 declare `cost INTEGER NOT NULL DEFAULT 0`.
- Each line carries the comment `-- micro-USD (USD x 1e6); $75 cap = 75000000 units`.
- The C15 trigger is money arithmetic. The companion is the integer type. The companion is present.
- D024 is active. D024 specifies INTEGER micro-USD for `traces.cost` and `query_events.cost`.
- The arithmetic holds: $75 x 1e6 = 75000000 micro-USD. D008 sets the cap at $75.
- backend/tests/test_schema_cost.py::test_cost_columns_are_integer_micro_usd asserts INTEGER, NOT NULL and default 0. The test covers `traces` and `query_events`.
- backend/tests/test_schema_cost.py::test_cost_aggregate_is_exact asserts `typeof(SUM(cost)) == 'integer'` and `total == 1600000`.
- SUM over INTEGER inputs is exact 64-bit arithmetic. D020 reads `SUM(query_events.cost)` for the cap. That comparison is exact now.
- The gate log gates@1fee793 records the RED control. A REAL revert fails both tests, EXIT=1.
- The RED failures name `('traces', 'REAL')` and `assert 'real' == 'integer'`. Both tests discriminate the type.
- The same entry records GREEN: `2 passed in 0.00s`, EXIT=0. The full gates.sh run shows `5 passed` and `gate suite ok: 11 gates + negative smokes in 7s (<60s)`.
- changes/scaffold-support-qa/reviews/fix-stop-1.md carries the same RED/GREEN evidence. The two artifacts agree.

## Regression scan evidence

- `git show 1fee793 --stat` lists 2 files. The diff edits deploy/migrations/0001_init.sql (2 lines) and adds backend/tests/test_schema_cost.py (34 lines).
- No file under backend/src/, web/, scripts/, contracts/ changed since 66eabce. Commits 958d307, 6659b9b, d3c40ed touch reviews/ and docs/ only.
- backend/src/taxdome_qa/ports.py, backend/src/taxdome_qa/api/__init__.py, gitleaks.toml, backend/Dockerfile and .github/workflows/ci.yml are unchanged. Optional findings F2, F3, F4, F5 stay open in docs/known-debt.md as DEGRADE rows.
- contracts/openapi.json and web/src/api/generated/schema.ts contain no `cost` field. No contract regression is possible.
- The proposal Data design lists `cost` without a type (changes/scaffold-support-qa/proposal.md:34). No contradiction exists.
- The MVP spec reads `SUM(query_events.cost)` for the cap (changes/build-support-qa-mvp/specs/qa-service/spec.md:100). This matches INTEGER micro-USD.
- The scaffold was never deployed. The migration edit carries no data risk.
- No product behavior was added. tests/test_smoke.py still passes three 501 route assertions. No existing test was modified.
- C8: the fix implements D024 exactly. fix-stop-1.md names D024. The row exists and is active. No `bundleRow: missing` claim exists.

## Notes (not findings)

- The gates@6659b9b entry pastes only gitleaks, hadolint, negative-smoke and timing output. Its pytest section is absent. Its recorded command is `bash scripts/gates.sh; echo EXIT=0`. That echo prints EXIT=0 regardless of the script result. The `gate suite ok` line still proves a pass. The gates@1fee793 entry carries the complete evidence for the reviewed commit.
- The RED control descriptions differ. fix-stop-1.md says "temp copy". The gate log command comment says sed in place, then restore. The file at HEAD is INTEGER and the tests pass. The outcome is verified either way.

children closed: n/a (no subagents spawned)
