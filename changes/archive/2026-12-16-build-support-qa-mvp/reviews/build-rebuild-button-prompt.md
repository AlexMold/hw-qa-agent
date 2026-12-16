Repo: /workspace/taxdome-help-qa (branch master). You are a fresh Implementer adding a dedicated GitHub Actions MANUAL BUTTON (workflow_dispatch) that ingests the documentation corpus and rebuilds the RAG index on demand (user request).

Read .github/workflows/nightly.yml FIRST — it already does the full ingest → index → deploy pipeline (live crawl best-effort → snapshot fallback on challenge → ensure index → wrangler deploy). MIRROR its steps exactly (same setup-python/node versions, same ingest dependency install, same Chromium install, same wrangler deploy command + env from secrets).

Create .github/workflows/rebuild-index.yml:
- name: "Rebuild RAG index (ingest + index)"  ← this is the button label in the GitHub Actions UI.
- on: workflow_dispatch ONLY (no schedule — this is the manual button; nightly.yml keeps the 03:00 schedule). Add an input:
    inputs:
      source:
        description: "Ingest source: live = crawl help.taxdome.com (Playwright); snapshot = rebuild from the committed corpus + embeddings cache (offline, fast)"
        type: choice
        options: [live, snapshot]
        default: live
- jobs: rebuild, runs-on ubuntu-latest, timeout-minutes: 15. Steps mirror nightly.yml:
  1. actions/checkout@v4
  2. actions/setup-python@v5 (python 3.12) + actions/setup-node@v4 (node 24) — same versions as nightly.yml
  3. install ingestion dependencies (same as nightly.yml: backend uv sync / pip install ingest deps)
  4. install Chromium for the live crawl (same as nightly.yml; only needed for source=live)
  5. Live rebuild best-effort when inputs.source == 'live': `python -m ingest --source=live` (Playwright in Docker per ingest/run_live_docker.sh OR the nightly approach — match nightly.yml exactly). On a Cloudflare challenge / non-zero exit → alert (::warning::) + fall back to `python -m ingest --source=snapshot`. When inputs.source == 'snapshot' → go straight to `python -m ingest --source=snapshot`.
  6. Ensure the index exists (snapshot) if live was skipped/failed (same guard as nightly.yml).
  7. Build web UI (npm ci + build) if nightly.yml does it before deploy.
  8. Deploy to Cloudflare (idempotent): `npx --yes wrangler deploy --config deploy/wrangler.jsonc` with env CLOUDFLARE_API_TOKEN=${{ secrets.CF_API_TOKEN }}, CLOUDFLARE_ACCOUNT_ID=${{ secrets.CF_ACCOUNT_ID }} (the index is baked into the container image, so a redeploy publishes the refreshed RAG index). Also `wrangler d1 migrations apply --remote` if nightly.yml does.
- The ingest live crawl uses WORKERS_AI_API_TOKEN=${{ secrets.CF_API_TOKEN }} + CF_ACCOUNT_ID for embeddings (match nightly.yml env names exactly).

VERIFY: the YAML parses (python -c "import yaml,sys; yaml.safe_load(open('.github/workflows/rebuild-index.yml'))" — pyyaml is in backend/.venv; or `npx --yes js-yaml`). Confirm the workflow_dispatch input + the step sequence match nightly.yml's working pipeline. Do NOT run the workflow (the Coordinator pushes + triggers it). Do NOT change nightly.yml.

LOCK RULE: do NOT edit any lockedFiles path (tests/*, web/e2e/*, tests/harness.py, tests/conftest.py, tests/run-locked.sh, web/playwright.config.ts) nor test-lock.json. You create ONLY .github/workflows/rebuild-index.yml. Commit it with EXPLICIT path — NEVER git add -A / changes/<id>/ / commit -am. `.context/` local-only: before commit `git status --porcelain | grep -F '.context'` must print nothing. No command >60s. Do NOT push (Coordinator pushes). Do NOT mark task checkboxes.
Stop and report: write changes/build-support-qa-mvp/reviews/build-stop-rebuild-button.md (the workflow created, the button label, the source input, the step mirror of nightly.yml, the YAML-parse verification, files changed), then `agents report`. Report ends `children closed: n/a`.