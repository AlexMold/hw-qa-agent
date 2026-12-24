# Runbook

Everything here is command-line; there are **no manual dashboard/UI steps**.
Order: rebuild the corpus → run the eval → deploy. One-time deploy setup is
section 4; after that, redeploy is one command (or a push to master).

## 1. Prerequisites

- Python 3.12, Node 24, Docker (running), git.
- Backend deps: `cd backend && uv sync --extra dev` (creates `backend/.venv`).
- Web deps: `cd web && npm ci`.
- Workers AI access for live embed/eval runs: env `CF_API_TOKEN` +
  `CF_ACCOUNT_ID` (account `24c0c5d2ecde8cde81184fb7c97bc42a`).
- Local dev secrets (never committed): `JWT_SECRET` (≥32 chars),
  `DEMO_PASSWORD`.

## 2. Rebuild the corpus (offline, reproducible)

```bash
python -m ingest --source=snapshot
```

Rebuilds `corpus/index/` (fts5.db + vectors.npy + manifest.json) from the
committed corpus + embeddings cache. No network needed when all chunk hashes
hit the cache. Verify against the committed ground truth:

```bash
backend/.venv/bin/pytest tests/cli/test_ingest.py -q
```

Live refresh (optional; best-effort, falls back to snapshot on a bot challenge):

```bash
python -m ingest --source=live
```

## 3. Run the eval

```bash
python -m eval.run --local          # in-process pipeline + live Workers AI
# or against a deployed/local HTTP service:
python -m eval.run --base-url https://<url>
```

Gates: acceptable ≥85%, citation precision ≥90% (denominator 50), abstention
≥9/10, advisory 100% on sensitive. Exit 0 iff all gates hold. Report +
per-question details land in `docs/evidence/`. Needs `CF_API_TOKEN`,
`CF_ACCOUNT_ID`, `JWT_SECRET`, `DEMO_PASSWORD` in the environment.

Local smoke of the whole service:

```bash
docker build -f deploy/Dockerfile -t taxdome-help-qa:local .
docker run -d -p 8000:8000 -e JWT_SECRET=<≥32> -e DEMO_PASSWORD=<pw> taxdome-help-qa:local
curl -sf localhost:8000/health
```

## 4. One-time deploy setup (the deployer runs these, in order)

Prereq: `wrangler login` (OAuth) or a deploy-scope `CLOUDFLARE_API_TOKEN`.
The token needs **Workers Scripts:Edit + Workers AI:Edit + D1:Edit** (deploy,
runtime AI/D1 calls, and the nightly re-embed all use it).

1. **GitHub repo secrets** (Settings → Secrets and variables → Actions):
   - `CF_API_TOKEN` — the deploy-scope token above (NOT a Workers-AI-only token)
   - `CF_ACCOUNT_ID` — `24c0c5d2ecde8cde81184fb7c97bc42a`
   - `JWT_SECRET` — random, ≥32 chars
   - `DEMO_PASSWORD` — the reviewer demo password
2. **Create the D1 database and fill its id** (both placeholders in
   `deploy/wrangler.jsonc`: the binding and `vars.D1_DATABASE_ID`):

   ```bash
   npx wrangler d1 create taxdome-help-qa
   # copy the printed database_id, then:
   sed -i '' 's/REPLACE_WITH_D1_DATABASE_ID/<database_id>/g' deploy/wrangler.jsonc   # macOS
   # Linux: sed -i 's/REPLACE_WITH_D1_DATABASE_ID/<database_id>/g' deploy/wrangler.jsonc
   ```
3. **Apply migrations (remote):**

   ```bash
   npx wrangler d1 migrations apply taxdome-help-qa --remote --config deploy/wrangler.jsonc
   ```
4. **Set the runtime secrets** (the container reads them at start):

   ```bash
   npx wrangler secret put JWT_SECRET --config deploy/wrangler.jsonc
   npx wrangler secret put DEMO_PASSWORD --config deploy/wrangler.jsonc
   npx wrangler secret put CF_API_TOKEN --config deploy/wrangler.jsonc
   ```
5. **Deploy — twice, to prove idempotency (R10.S1):**

   ```bash
   bash scripts/deploy.sh && bash scripts/deploy.sh
   ```

   (`scripts/deploy.sh` = build the UI + `npx wrangler deploy --config
   deploy/wrangler.jsonc`; the container image, index included, is rebuilt by
   wrangler. Both runs must exit 0.) The public URL is printed by wrangler
   (`https://taxdome-help-qa.<subdomain>.workers.dev`). First traffic after a
   fresh deploy can take a few seconds while the container provisions.
6. **Log visibility:**

   ```bash
   npx wrangler tail --config deploy/wrangler.jsonc
   ```
7. **Reviewer access (D009):** send the demo password to the reviewers **by
   email** — never commit it. Reviewers open the URL, enter the password +
   their name, and chat.
8. **Push the submission** (remote already configured):

   ```bash
   git push -u origin master
   ```

## 5. Redeploy (continuous)

- **Push to master** → `.github/workflows/deploy.yml` builds the UI, applies
  D1 migrations `--remote`, runs `wrangler deploy`, and syncs the runtime
  secrets from GitHub secrets. Manual trigger: `workflow_dispatch`.
- **Nightly 03:00 UTC** → `.github/workflows/nightly.yml` rebuilds the index
  (live crawl, snapshot fallback on challenge) and redeploys (≤15 min job).
- Ad-hoc: `bash scripts/deploy.sh` (idempotent, safe to run twice).
- Secret rotation: `wrangler secret put …` then redeploy; the container picks
  new values on its next start.

## 6. Post-deploy evidence (CF-observed; gathered against the live URL)

The locked platform tests assert committed evidence JSONs in `docs/evidence/`.
They are written only from real observations — never estimated:

- `deploy.json` — two clean-checkout deploy runs (exit codes), the public URL,
  `reviewer_access: "email"`, `logs: "wrangler tail"` + a tail sample.
- `nightly-refresh.json` — a `workflow_dispatch` run of nightly.yml (or the
  03:00 schedule run): run id, trigger, elapsed ≤15 min, exit 0, steps
  `["rebuild", "wrangler deploy"]`.
- `cold-start.json` — sleep→/health-200 seconds (≤60) from `wrangler tail` or
  the dashboard, no keep-warm crons (only the 03:15 retention cron, D027),
  warm TTFT (≤2 s).
- `latency-warm.json` — k6 against the warm URL:
  `k6 run -e BASE_URL=https://<url> -e TOKEN=<jwt> scripts/load.js`
  (ramp ≤2 rps, 20 concurrent streams, over-limit burst → 429 + Retry-After);
  retrieval/ttft p95 from the per-turn spans (`python -m eval.export_events`)
  or `python -m eval.run --base-url https://<url>`.

Then re-run the locked suite: `sh tests/run-locked.sh tests/cli/test_platform.py`.

## 7. Operations

- **Retention**: 03:15 UTC cron DELETEs rows older than 30 days (all six
  tables, FK-safe order); local evidence: `docs/evidence/retention.json`.
- **Spend cap**: MTD `SUM(query_events.cost)` (integer micro-USD); alert at
  80% of $75, hard 503 at 100%. Reset is calendar-month based.
- **Analytics export**: `python -m eval.export_events` (JSONL/CSV).
- **Index anomaly**: a rebuild parsing <90% of the previous non-empty article
  count is refused; the previous index stays active (check the nightly log).