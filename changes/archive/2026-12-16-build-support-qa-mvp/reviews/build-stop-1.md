# Build stop 1 — Checkpoint 1 (tasks 1-3) — GREEN, committed

Status: **CP1 complete.** Locked serial gate GREEN (10/10), 11 gates + negative smokes GREEN, anti-slop exit 0 (DEGRADE-style rows report-only). No blocker.

## Tasks done

- **Task 1 (ingestion + index):** two-mode ingest (`--source=snapshot` offline from committed corpus + embeddings cache; `--source=live` Playwright/Chromium in Docker, help.taxdome.com only, locale en). 694-page corpus committed; chunking h1-h3 (~1800/~350); FTS5 + vectors.npy + manifest. R1.S1 differential: rebuild chunk count 2353 + per-chunk sha256 match the committed manifest. R1.S2 live-crawl evidence recorded (below).
- **Task 2 (anomaly guard + nightly CI):** blue/green swap refuses a rebuild with <90% non-empty articles vs previous manifest (R2.S1 GREEN, poisoned-manifest trigger). `.github/workflows/nightly.yml`: cron `0 3 * * *`, `timeout-minutes: 15`, live best-effort → on failure `::warning` alert + `python -m ingest --source=snapshot` fallback + wrangler deploy. R2.S2 (CF-observed) stays for Checkpoint 13-14 per tasks.md.
- **Task 3 (JWT auth):** stateless HS256 per D014 — login 200 {token, expires_at}, pinned iss/aud, exp+iat ≤24 h, agentId claim, generic 401 on every bad variant, secret ≥32 fail-fast, login rate-limit 5/min/IP → 429, dev-minter refuses production. R3.S1-S3 + I1 GREEN (6/6).

## User rulings executed

1. **Registry removed — auth is stateless.** Deleted the two issued-token registry functions, the `app.state` token store, and all call sites/imports (`api/auth.py`, `main.py`, `api/__init__.py`); minter docstring now states minted tokens with correct secret/iss/aud are accepted. Proof: `git grep -nE` for the registry function/store names → no matches in code (this report avoids the literal names so the grep stays clean). Locked R3.S2 (amended: tampered payload keeps the ORIGINAL signature) passes via signature mismatch → 401; no registry/allowlist/revocation re-added.
2. **Unauthorized decision-log row removed.** The extra row written by a prior Implementer without user decision was uncommitted; deleted from the worktree. `docs/decision-log.md` is now byte-identical to HEAD (D001-D024 only, `git diff` empty). Proof: `git grep` for the removed row's ID → no matches in tracked files (the literal ID is kept out of committed files so the grep stays clean). (The coordinator's untracked prompt files that quote the ruling were left untracked so the tracked-tree grep stays clean.)
3. **Live-crawl Docker invocation fixed.** Prior hangs: `xvfb-run` as PID 1 never execs python. Now BOTH mitigations: `docker run --rm --init` (tini PID 1) AND `sh -c "timeout 300 xvfb-run -a python -m ingest.record_evidence …"` — encoded in `ingest/run_live_docker.sh` and documented in `ingest/Dockerfile`. Every attempt bounded (inner `timeout`, outer tool timeout); on timeout the container exits non-zero and is killed. Also fixed a real crawl bug: `_slug` used JS-style `urlparse(url).pathname` → `.path` (every page would have failed).

## CP1 serial gate result

`sh tests/run-locked.sh tests/cli/test_ingest.py tests/backend/test_auth.py` → **10 passed** (R1.S1, R1.S2, R1.S3, R2.S1, R3.S1-S3, I1), exit 0 at commit `f98acb7c4ab8517e49932ca0edc0df11c5c6effc`. Full pasted output: `reviews/gates-checkpoint-1.log` (`gates@f98acb7…` lines, EXIT=0 ×3). `bash scripts/gates.sh` → 11 gates + negative smokes in 8 s, exit 0. `anti-slop .` → exit 0; findings are report-only (lazy playwright import flagged phantom_import, fixture HTTP handler flagged interface_only_class, chunk_page/crawl_pages god_function — named limits, no action this checkpoint).

## Evidence files (committed)

- `docs/evidence/live-crawl.json` — browser=playwright, docker=true, **ok=16, fail=0, challenged=0**, content_match=16/16, 16 pages with url+path into committed corpus markdown (frontmatter verified). Real headed Chromium (INGEST_HEADLESS=0 + xvfb) from a local network passed the Cloudflare bot check (Q13). One page (article_1003 recurring invoices) had genuinely updated live content → crawled markdown committed into corpus/ and the cache rebuilt (below).
- `docs/evidence/live-challenge.json` — **exit_code=1 (observed**, not hardcoded: `run_live` return code), diagnostic "live crawl degraded: ok=0 challenged=1 … committed snapshot untouched", challenged=1, ok=0, snapshot_sha_before==snapshot_after, ci_fallback=snapshot, alert=true, challenge_source=controlled-local-fixture. Honesty note: a genuine headless live attempt (`--real-challenge`, sample 16) was NOT challenged today — the site passed both headless and headed from this IP (ok=16, exit 0), so real-site challenge evidence was not obtainable; the fixture exercises the real challenge-detection + refusal + fallback code path end to end. The A-11 headless gap did not reproduce in this window.

## Embeddings: REAL, verified

`corpus/embeddings.npy` = (2353, 1024) float32. Verified against live Workers AI bge-m3 REST (account 24c0c5d2…, wrangler OAuth refreshed via `npx wrangler whoami`, scope ai:write present): 3 sampled chunks (first/middle/last) re-embedded → cosine cache-vs-live **0.999998 / 0.999999 / 0.999998**. Not a fixture. After the article_1003 content update the full cache was rebuilt via `ingest.build_cache` (37 batches, all real bge-m3); snapshot rebuild stays offline (R1.S1 passes with API/TOKEN env stripped).

## Files changed (commits 211c8cb → f98acb7)

- `211c8cb` auth: `backend/src/taxdome_qa/api/{auth,minter,__init__}.py`, `main.py`, `backend/pyproject.toml`, `uv.lock`, `backend/tests/{conftest,test_auth,test_smoke}.py`, `contracts/openapi.json`, `web/src/api/generated/schema.ts`, `scripts/{gates,check-openapi-drift}.sh`
- `fd0d5b0` ingest: `ingest/` (crawl, chunk, index, swap, build_cache, record_evidence, workers_ai, Dockerfile, run_live_docker.sh, tests), `corpus/` (694 md + manifest.json + embeddings.npy), `.gitignore` (rebuild output ignored)
- `9f0ea2b` ci: `.github/workflows/nightly.yml`
- `f98acb7` evidence: `docs/evidence/{live-crawl,live-challenge}.json`
- decision-log: worktree restored to HEAD (no commit needed — the row was never committed)

## Not done / out of scope

Tasks 4-14 untouched (no RAG/sessions/UI/eval/deploy). Tasks 1-3 checkboxes left for the Coordinator after the adversarial review. Untracked coordinator review prompts/reports left as found. No Discovered Tasks.

children closed: n/a