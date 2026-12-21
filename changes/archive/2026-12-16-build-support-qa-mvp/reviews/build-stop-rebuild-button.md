# Build stop report: manual rebuild-index workflow

## What was created

`.github/workflows/rebuild-index.yml` — a dedicated GitHub Actions **manual button** (`workflow_dispatch` only, no schedule).

- **Button label:** `Rebuild RAG index (ingest + index)`
- **Input:** `source` (type `choice`, options `live` | `snapshot`, default `live`)
  - `live` = crawl help.taxdome.com (Playwright); on challenge/failure falls back to snapshot with `::warning::`
  - `snapshot` = rebuild from committed corpus + embeddings cache (offline, fast)
- **Job:** `rebuild`, `runs-on: ubuntu-latest`, `timeout-minutes: 15`.

## Step mirror of nightly.yml

| nightly.yml step | rebuild-index.yml step |
|---|---|
| `actions/checkout@v4` | same |
| `actions/setup-python@v5` python `"3.12"` | same |
| `actions/setup-node@v4` node `"24"`, npm cache `web/package-lock.json` | same |
| Build web UI: `cd web && npm ci && npm run build` | same |
| Install ingestion deps: `pip install numpy httpx playwright` | same |
| Chromium: `python -m playwright install --with-deps chromium` | same, guarded `if: inputs.source == 'live'` |
| Live rebuild: `python -m ingest --source=live`, env `WORKERS_AI_API_TOKEN=${{ secrets.CF_API_TOKEN }}`, `CF_ACCOUNT_ID=${{ secrets.CF_ACCOUNT_ID }}` | same, guarded `if: inputs.source == 'live'`, `id: live`, `continue-on-error: true` |
| Alert + fallback: `::warning::` + `python -m ingest --source=snapshot` on `live.outcome == 'failure'` | same |
| Ensure index exists: `test -f corpus/index/manifest.json || python -m ingest --source=snapshot` on `live.outcome == 'success'` | same |
| Deploy: `npx --yes wrangler deploy --config deploy/wrangler.jsonc` with `CLOUDFLARE_API_TOKEN` / `CLOUDFLARE_ACCOUNT_ID` | same |

Added step for the manual `snapshot` choice: `Snapshot rebuild (manual source=snapshot)` runs `python -m ingest --source=snapshot` when `inputs.source == 'snapshot'`.

`nightly.yml` does not run D1 migrations, so neither does this workflow (migrations stay in `deploy.yml`).

## Verification

- YAML parses cleanly with `npx --yes js-yaml .github/workflows/rebuild-index.yml` (exit 0); `on.workflow_dispatch.inputs.source` shows type `choice`, options `["live", "snapshot"]`, default `"live"`; step sequence verified.
- `git status --porcelain | grep -F '.context'` printed nothing before commit.
- Committed with explicit path: `b63f2f1` — only `.github/workflows/rebuild-index.yml`. Not pushed; no locked files or checkboxes touched; `nightly.yml` unchanged.

## Files changed

- `.github/workflows/rebuild-index.yml` (new)
- `changes/build-support-qa-mvp/reviews/build-stop-rebuild-button.md` (this report)

children closed: n/a
