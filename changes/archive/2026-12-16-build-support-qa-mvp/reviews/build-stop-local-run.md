# Build stop report: README local-run + Docker image local DB

Goal: a reviewer can run locally from a clean checkout. Three points — local DB
(`D1_LOCAL_PATH` + schema), README clarity on Workers AI / the no-token path, and
a clean-container verification with redacted evidence.

## POINT 1 — local run works (D1_LOCAL_PATH + local schema)

`deploy/Dockerfile`:
- `COPY deploy/migrations ./deploy/migrations`.
- Build-time `RUN python -c "...sqlite3..."` initializes a local SQLite template
  `/app/var/local.db` from `deploy/migrations/0001_init.sql` (all 6 tables).
- The existing `chown -R appuser:appuser /app` already covers `/app/var`, so it is
  owned/writable by uid 10001 (verified in-image: `var uid 10001 writable True`,
  `db uid 10001`).
- **No `ENV D1_LOCAL_PATH`** — production keeps using Cloudflare D1 REST
  (`D1_DATABASE_ID` via `deploy/wrangler.jsonc`). The template only takes effect
  when the operator passes `-e D1_LOCAL_PATH=/app/var/local.db`.

`README.md` "Run locally":
- Option A (docker): added `-e D1_LOCAL_PATH=/app/var/local.db`; kept
  JWT_SECRET / DEMO_PASSWORD / CF_API_TOKEN / CF_ACCOUNT_ID.
- Option B (dev): added `mkdir -p var && sqlite3 var/local.db < deploy/migrations/0001_init.sql`
  plus the Python `sqlite3` equivalent (no CLI), and `export D1_LOCAL_PATH=...`.
  Added a `D1_LOCAL_PATH` row to the env table.
- Added a "Local vs production storage" note: local sessions live in the local
  SQLite file (ephemeral in the container, resets on rebuild; git-ignored in dev);
  production uses Cloudflare D1.

## POINT 2 — Workers AI + the no-token path (prominent, top of "Run locally")

Added a blockquote stating the AI calls (`bge-m3` question embedding + the chat
answer) run on **Cloudflare Workers AI**, so a local run needs your **own**
`CF_API_TOKEN` (free Cloudflare account, Workers AI enabled) + `CF_ACCOUNT_ID`.
Without a token, the easiest path is the **live URL** in the browser
(<https://taxdome-help-qa.alex-gribcov-engineer.workers.dev>, demo password by
email) — the deployed service runs the AI server-side, so only the password is
needed.

## POINT 3 — clean-container verification (PASS)

Build from committed state: `web/dist` is git-ignored, so it was built from the
committed `web/` sources first (`npm ci && npm run build`, exit 0 — the same step
`scripts/deploy.sh`/CI run), then `docker build --no-cache -f deploy/Dockerfile
-t taxdome-help-qa:verify .` → **exit 0**. The index rebuilt in-build from the
committed corpus + cache: **chunk_count=2353 page_count=694 dim=1024**.

Run: `docker run -d --name taxdome-verify -p 8000:8000 -e D1_LOCAL_PATH=/app/var/local.db`
with a **TEMP** demo password (not the reviewer one), a random JWT_SECRET, and the
env Workers-AI token (`CF_API_TOKEN`/`CF_ACCOUNT_ID` from the launch environment;
wrangler OAuth blocked by policy — env token only).

| check | result |
|---|---|
| `/health` | **200** (cold start a few s) |
| `POST /api/auth/login` {password, agent_name:"reviewer"} | **200** → JWT |
| `POST /api/chat` {"question":"How do I reset a client password?"} Bearer | **200**, SSE `sources` → `token` → `done` |
| answer | grounded text (steps: Info tab → three dots → reset link), **not abstained** |
| source links | **4** `help.taxdome.com` URLs, incl. `article/222-how-to-reset-clients-password` |

Answer excerpt (first ~200 chars):
> To initiate resetting a client's password by sending a link to their email, follow these steps:
> 1. Go to the Info tab of the account's profile.
> 2. Click the three dots to the right of the client's em

Evidence: `docs/evidence/local-run.json` (`pass: true`). **Secrets redacted** —
no JWT_SECRET, DEMO_PASSWORD, CF_API_TOKEN or JWT in the file (grep for
`tmp-|eyJ|Bearer|JWT_SECRET=|DEMO_PASSWORD=` → 0 matches). Cleanup: container
**stopped + removed** (both exit 0; `docker ps -a` shows none).

## Two accuracy notes (deviations from the literal prompt, kept honest)

1. **`web/dist` is git-ignored and absent on a clean checkout.** The literal
   `docker build ... .` alone fails at `COPY web/dist`. Fix: README Option A now
   documents the UI build step (`npm ci && npm run build`) before `docker build`,
   matching the existing design ("web/dist is produced by scripts/deploy.sh / CI
   before the image build"). Verification built it from committed sources, so
   every image input derives from the committed state. No node stage added to the
   Dockerfile (keeps the production build flow unchanged; minimal change).
2. **`eval.run --base-url` is NOT token-free.** `ServiceRunner` still constructs
   `WorkersAI()` and its **judge** calls Workers AI (`eval/run.py:267,332`), so the
   full eval needs a CF token even against the live URL. The README therefore
   presents the **browser live URL** as the token-free path and states accurately
   that `--base-url` points the *chat* at the deployed service but its judge still
   needs a token. (The prompt's "needs only the demo password, no CF token" claim
   does not hold for the judge; written accurately rather than smoothed over.)
3. Minor: Option B uses `export D1_LOCAL_PATH="$PWD/var/local.db"` (absolute)
   instead of the literal relative `var/local.db`, because uvicorn runs from
   `backend/` and a relative path would resolve to `backend/var/local.db` —
   mismatching the root-level init. Absolute resolves correctly from both cwds.

## VERIFY gates

- `bash scripts/gates.sh` → **EXIT=0** (11 gates + negative smokes in 12s, <60s).
  `deploy/Dockerfile` also linted directly: `hadolint/hadolint:v2.12.0` → **exit 0**
  (the gates.sh hadolint gate targets `backend/Dockerfile`, unchanged).
- `timeout 120 sh tests/run-locked.sh tests/cli/test_ingest.py tests/backend/test_auth.py`
  → **EXIT=0**, **10 passed** (no regression from the Dockerfile change).
- No locked files touched (`tests/*`, `web/e2e/*`, `test-lock.json`,
  `web/playwright.config.ts` unchanged). No task checkboxes marked. Not pushed.
- `.context` hygiene: `git status --porcelain | grep -F '.context'` → nothing;
  `git log --name-only | grep -F '.context'` → nothing. `var/` git-ignored.

## Files changed

- `deploy/Dockerfile` (migrations COPY + build-time local.db template; no ENV D1_LOCAL_PATH)
- `README.md` (Run locally: no-token blockquote, Option A UI build + D1_LOCAL_PATH,
  Option B schema init + D1_LOCAL_PATH, local-vs-production note, env table)
- `docs/evidence/local-run.json` (new, redacted verification evidence)
- `changes/build-support-qa-mvp/reviews/build-stop-local-run.md` (this report)
- `changes/build-support-qa-mvp/reviews/build-local-run-prompt.md` (prompt retention)

children closed: n/a
