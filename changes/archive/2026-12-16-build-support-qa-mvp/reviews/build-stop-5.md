# Build stop 5 — CP5 PREPARATION PHASE (tasks 13, 14)

Status: **PREPARATION COMPLETE + committed. Local-checkable locked subset GREEN
(4/9); CF-observed subset RED (5/9) pending the user's manual deploy — expected,
no evidence fabricated.** Full CP5 GREEN happens in the post-deploy phase
(Coordinator gathers evidence + re-runs). Task checkboxes and the checkpoint
box are NOT marked (Coordinator only).

Commits (red@bc007b0 is the ancestor):
- `e93ed8e` production Dockerfile + .dockerignore + static-UI mount in main.py
- `5759df7` deploy/worker.ts + deploy/wrangler.jsonc + .gitignore/gitleaks tooling-dir rows
- `9ecb862` cost_estimate.py + deploy.sh + deploy.yml + nightly/ci workflow fixes
- `c283af8` proposal.md + docs (service/runbook/known-limits/agent-prompts) + check-docs.sh
- (this report + gate log + prompt/route retention committed after)

History note (honest): the first commit attempt raced a parallel message-file
write, producing two commits whose messages did not match their contents.
Nothing was pushed; the branch was reset to bc007b0 and re-committed in four
sequential steps with per-batch message files. Contents are identical; the
final history above is the truthful one.

## Artifacts prepared (task 13)

- **deploy/Dockerfile** — python:3.12-slim; backend pip-installed; tiktoken
  cl100k encoding baked (no runtime download); index REBUILT inside the build
  via `python -m ingest --source=snapshot` from the committed corpus +
  embeddings cache (offline; verified in-build: chunk_count=2353,
  page_count=694, dim=1024 — matches the committed manifest); web/dist baked;
  ENV INDEX_DIR/WEB_DIST; non-root uid 10001; EXPOSE 8000; uvicorn CMD.
  `.dockerignore` keeps `.context/`, .git, node_modules, tests, var out of the
  image. `docker build` EXIT=0; hadolint EXIT=0; local boot→/health **1 s**,
  wrong-password login **401**, UI served (local indicator only).
- **deploy/worker.ts** — Durable Object Container API (the `default` scheduling
  policy is deprecated per current Cloudflare docs): singleton `QaContainer`
  DO starts `standard-1` (0.5 vCPU/4 GiB/8 GB) with `enableInternet: true`
  (Workers AI + D1 REST egress) and runtime secrets passed as env at start();
  /health readiness probe; 10-min idle timeout (keep-warm pings every 5 min
  keep it warm in business hours, scale-to-zero outside). Worker fetch routes
  `/api/*` + `/health` to the container, everything else to Static Assets.
  scheduled handler: keep-warm/pre-warm crons ping /health; `15 3 * * *`
  dispatches to deploy/retention-cron.ts (30-day DELETE, already shipped CP4).
- **deploy/wrangler.jsonc** — containers (durable_object policy, images.base
  dockerfile ./Dockerfile, build_context ".."), DO binding + exports (sqlite),
  assets ../web/dist (SPA fallback), D1 binding with
  `REPLACE_WITH_D1_DATABASE_ID` placeholder (binding + vars.D1_DATABASE_ID),
  vars (CF_ACCOUNT_ID, CHAT_MODEL gemma-4-26b-a4b-it, CHAT_FALLBACK_MODEL
  glm-4.7-flash), observability enabled, crons `55 7 * * 1-5`,
  `*/5 8-19 * * 1-5`, `0 20 * * 1-5`, `15 3 * * *`. Locked-test JSON parse
  (comment-strip) respected: no `//` inside string values.
- **Migrations** — schema unchanged since 0001 (verified every store INSERT
  column list vs 0001_init.sql); NO 0002 added. `npx wrangler d1 migrations
  apply taxdome-help-qa --local` EXIT=0 (19 commands).
- **scripts/cost_estimate.py** — $17.63/mo at 1,000 queries/day: workers_paid
  5.00 + container 11.13 (standard-1, ~300 awake h, included quotas applied) +
  workers_ai 1.50 (chat primary/fallback $0 free-plan; bge-m3 query+nightly
  embeds; 4 judge runs @ $0.34; 1 gpt-oss-120b switch run) + d1 0.00 (within
  included rows/storage). Named assumptions A1–A6 in the docstring; exit 0
  iff ≤ $75 (D008). Pricing: D015/D019/D020 + published Cloudflare rates.
- **scripts/deploy.sh** — build UI (npm ci + build) + `npx wrangler deploy
  --config deploy/wrangler.jsonc`; idempotent, safe twice; the image (index
  included) is rebuilt by wrangler, so no host Python needed.
- **scripts/load.js** — unchanged (shipped task 9): k6 ramp ≤2 rps, 20-stream
  hold, 25 rps burst → 429 + Retry-After, total p95 ≤10 s threshold, BASE_URL
  env. Retrieval/ttft p95 come from per-turn spans / `eval.run --base-url`
  (runbook §6). Coordinator runs it post-deploy.
- **.github/workflows/deploy.yml** (user request) — on push to master +
  workflow_dispatch: checkout → node 24 → build web/dist → `wrangler d1
  migrations apply --remote` → `wrangler deploy` → secret sync (JWT_SECRET,
  DEMO_PASSWORD, CF_API_TOKEN from GitHub secrets via `wrangler secret put`).
  Uses CLOUDFLARE_API_TOKEN/CLOUDFLARE_ACCOUNT_ID env like nightly.yml.
- **.github/workflows/nightly.yml** — added the web/dist build step (assets
  directory must exist for `wrangler deploy`); cron `0 3 * * *` + rebuild +
  deploy unchanged (locked R2.S2 greps hold).
- **.github/workflows/ci.yml** — discovered necessity (recorded, not in the
  task Files list): branch was renamed main→master (CI would never run) and
  the docker job still asserted the scaffold 501 stub. Now: push master,
  production image build from repo root, boot check /health 200 + login 401 +
  UI root. Gates suite untouched.
- **backend/src/taxdome_qa/main.py** — static-UI mount (WEB_DIST env or
  repo web/dist) so the container serves the built UI locally; production
  edge serving stays Workers Static Assets. No OpenAPI change (drift gate
  green); CP1-4 locked subset re-run GREEN (47 pytest + 3 e2e).
- **.gitignore / gitleaks.toml** — `.wrangler/` local tooling state ignored +
  allowlisted (same class as var/; the gitleaks "leak" was wrangler's TLS
  metadata cache cf.json, not a credential).

## Docs authored (task 14, our own words; no .context content)

- **proposal.md** (root, 1256 words ≤1500): audience/problem, FR table (12
  rows, each mapped to locked tests), NFR table (numbers + verification),
  how-we-know (locked suite red→green, eval gates 0.88/0.90/10-10/1.0,
  differential tests, evidence, honest quality-switch 0.78), rollout/handoff,
  risks/assumptions/open questions. All locked topic greps pass.
- **docs/service.md** — architecture diagram, API + SSE contract, env
  contract, pipeline stages, corpus/index (694 pages / 2353 chunks / bge-m3
  1024d), model table, verification entry points.
- **docs/runbook.md** — rebuild (`ingest --source=snapshot`) → eval
  (`eval.run`) → redeploy (`wrangler deploy`), no manual UI steps; the exact
  one-time deploy sequence (below); post-deploy evidence contracts; ops.
- **docs/known-limits.md** — extended: ≤10% silent-loss guard limit (task 2),
  task 13 deploy cuts (single instance, standard-1 sizing, secrets fixed at
  start, evidence post-deploy), task 14 PRODUCTION gaps (identity/SSO, scale,
  guard coverage, data lifecycle, ingestion, eval) + conscious scope cuts.
- **docs/agent-prompts.md** — workflow roles + verbatim core contracts
  (Test Author, Implementer TDD/lock/commit rules, reviewer bias + mechanical
  aggregation); full prompts indexed in reviews/*-prompt.md (committed).
- **scripts/check-docs.sh** — existence + required content + word cap; EXIT=0.

## Local check results (all run, honest exits)

| check | result |
|---|---|
| locked `tests/cli/test_platform.py` BEFORE prep (red@bc007b0) | 9 failed, EXIT=1 (logged) |
| locked `tests/cli/test_platform.py` AFTER prep (gates@c283af8) | **4 passed** (R10.S3, R11.S1–S3), 5 failed (CF-observed), EXIT=1 (logged) |
| `bash scripts/gates.sh` | 11 gates + negative smokes, 10 s, EXIT=0 |
| `anti-slop .` | EXIT=0 report-only; pre-existing judged rows; cost_estimate.py deficit 0.0 |
| CP1-4 locked subset (regression after static mount) | 47 pytest + 3 e2e, EXIT=0 |
| `scripts/cost_estimate.py` | $17.63 ≤ $75, EXIT=0 |
| `scripts/check-docs.sh` | docs ok (1256 words), EXIT=0 |
| `docker build -f deploy/Dockerfile .` | EXIT=0; in-build index 2353/694/1024 |
| local container boot | /health 200 in 1 s; login 401; UI served |
| `wrangler d1 migrations apply --local` | 0001 applied, 19 commands, EXIT=0 |
| hadolint deploy/Dockerfile | EXIT=0 |

## CF-observed tests PENDING deploy (do not fabricate)

R2.S2 (nightly-refresh.json), R5.S5 (latency-warm.json), R6.S2
(cold-start.json), R10.S1/R10.S2 (deploy.json + live /health + login-401
probe). Evidence contracts are in the locked test docstrings + runbook §6.
The Coordinator gathers them against the user-provided public URL after the
manual deploy, then re-runs the locked suite for the full CP5 GREEN.

## EXACT deploy runbook for the user (also docs/runbook.md §4)

Prereq: `wrangler login` (OAuth). Token scopes: Workers Scripts:Edit +
Workers AI:Edit + D1:Edit.

1. GitHub repo secrets: `CF_API_TOKEN` (deploy scope), `CF_ACCOUNT_ID` =
   `24c0c5d2ecde8cde81184fb7c97bc42a`, `JWT_SECRET` (random ≥32),
   `DEMO_PASSWORD`.
2. `npx wrangler d1 create taxdome-help-qa` → fill the printed database_id
   into BOTH placeholders in deploy/wrangler.jsonc:
   `sed -i '' 's/REPLACE_WITH_D1_DATABASE_ID/<id>/g' deploy/wrangler.jsonc`
   (macOS; Linux: `sed -i`). Commit the filled config.
3. `npx wrangler d1 migrations apply taxdome-help-qa --remote --config deploy/wrangler.jsonc`
4. `npx wrangler secret put JWT_SECRET --config deploy/wrangler.jsonc`
   `npx wrangler secret put DEMO_PASSWORD --config deploy/wrangler.jsonc`
   `npx wrangler secret put CF_API_TOKEN --config deploy/wrangler.jsonc`
5. `bash scripts/deploy.sh && bash scripts/deploy.sh` (idempotent, R10.S1;
   public URL printed by wrangler).
6. `npx wrangler tail --config deploy/wrangler.jsonc` (log visibility).
7. Reviewer password → **email** (D009, user action; never in the repo).
8. `git push -u origin master` (remote git@github.com:AlexMold/hw-qa-agent.git
   already added) → deploy.yml redeploys on every push; nightly.yml refreshes
   the index at 03:00 UTC.

Note: first traffic after a fresh deploy may take seconds while Cloudflare
provisions the container; the readiness probe waits for /health.

## Files changed

deploy/Dockerfile (new), deploy/worker.ts (new), deploy/wrangler.jsonc,
.dockerignore (new), .gitignore, gitleaks.toml,
backend/src/taxdome_qa/main.py, scripts/cost_estimate.py (new),
scripts/deploy.sh (new), scripts/check-docs.sh (new),
.github/workflows/deploy.yml (new), .github/workflows/nightly.yml,
.github/workflows/ci.yml, proposal.md (new), docs/service.md (new),
docs/runbook.md (new), docs/known-limits.md, docs/agent-prompts.md (new),
changes/build-support-qa-mvp/reviews/{gates-checkpoint-5.log, build-stop-5.md,
build-cp5-prompt.md, route-checkpoint-5.json}.
No lockedFiles path touched; no specs/ or decision-log edits; no task
checkboxes marked; no remote deploy; no GitHub push.

children closed: n/a (no subagents spawned)