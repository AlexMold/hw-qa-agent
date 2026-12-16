# Fix: bound the live crawl step in both workflows

## Change

Both `.github/workflows/nightly.yml` and `.github/workflows/rebuild-index.yml`
had an unbounded live crawl step:

```
run: python -m ingest --source=live
```

Changed in both files to:

```
# Bound the live crawl (CI datacenter IP hits the Cloudflare challenge); on timeout/failure fall back to snapshot.
...
run: timeout 180 python -m ingest --source=live
```

`timeout` is GNU coreutils on `ubuntu-latest`; it sends SIGTERM after 180 s, the
step exits non-zero, `continue-on-error: true` on the `live` step lets the job
continue, and the existing `if: steps.live.outcome == 'failure'` step runs
`python -m ingest --source=snapshot`. Nothing else changed: no other step, no
cron, no `timeout-minutes: 15`, no fallback logic.

Job budget after the fix: setup ~1 min + live ≤3 min + snapshot ~10 s + deploy
~4 min = well under the 15 min job timeout.

## Verification

- Both YAML files parse. Note: `backend/.venv/bin/python` and system `python3`
  have no PyYAML (`ModuleNotFoundError: No module named 'yaml'`), so the requested
  exact command could not run. Validated with `npx --yes js-yaml` on both files:
  both parsed, exit 0 → `YAML OK`.
- `grep -n "timeout 180"` finds the new command in both files
  (`nightly.yml:45`, `rebuild-index.yml:49`).
- `git status --porcelain | grep -F '.context'` printed nothing.
- Workflow not triggered (left to Coordinator).

## Root cause in `ingest/crawl.py` (report only, no product code changed)

`crawl.py` does **not** abort on the first challenge. `crawl_pages` builds a
worker per URL from `corpus_urls` (694 committed pages) and awaits
`asyncio.gather(*(worker(u) for u in urls))`; `run_live` only checks
`report["challenged"] > 0` after the whole gather finishes.

Per challenged page a worker can spend up to:
- `page.goto(..., timeout=45000)` (45 s), plus
- the challenge resolution poll: 60 × 500 ms = 30 s while the title stays
  "Just a moment".

With default concurrency 5, 694 pages ≈ 139 waves. Even if every page hits the
challenge and takes only the 30 s poll (no goto timeout), that is
~139 × 30 s ≈ 70 min; with goto timeouts it is longer. The 15 min job timeout
therefore kills the workflow before the fallback step can run — matching the
CANCELLED observation.

Recommendation for a follow-up (fail-fast, not required for R2.S2 since
`timeout 180` already bounds the job): in `crawl_pages`, set an
`asyncio.Event` on the first observed challenge and have workers short-circuit
(return immediately) when it is set, or cancel pending tasks once
`stats["challenged"] > 0`. Then a datacenter-IP run exits in seconds instead of
minutes. Left to product code per instructions.

## Files changed

- `.github/workflows/nightly.yml`
- `.github/workflows/rebuild-index.yml`
- `changes/build-support-qa-mvp/reviews/fix-stop-nightly-timeout.md` (this report)
