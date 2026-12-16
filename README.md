# TaxDome Help Q&A

An internal chatbot that answers Support questions from the public TaxDome help
docs ([help.taxdome.com](https://help.taxdome.com)). Ask a question → get a
grounded answer **with source links**, or an honest *"I don't know"* when the
docs don't cover it. It never makes things up.

- **Backend:** Python / FastAPI · **UI:** React + Material-UI · **AI:** Cloudflare Workers AI
- **Live demo:** <https://taxdome-help-qa.alex-gribcov-engineer.workers.dev> (password by email)
- **Demo video:** [docs/demo.webm](docs/demo.webm) — full-quality 1280×720 Playwright recording of the live service.

![Demo: sign in → ask a real question (not from the eval set) → streamed grounded answer with source links](docs/demo.gif)

---

## How it works

### Indexing (offline: image build + nightly)

```mermaid
flowchart TD
    subgraph SRC["Corpus source (D010/D011)"]
        HC["help.taxdome.com<br/>(no sitemap/API, behind a Cloudflare bot check)"]
        LIVE["--source=live<br/>Playwright in Docker<br/>article/main → markdown"]
        SNAP["--source=snapshot<br/>corpus/*.md committed in git<br/>694 pages"]
        HC --> LIVE
        LIVE -- "bot challenge / low page yield<br/>→ exit 1, snapshot untouched" --> SNAP
        LIVE -- ok --> SNAP
    end

    SNAP --> CHUNK["Chunk on h1–h3<br/>~1800 chars, 350 overlap<br/>sha256 per chunk → 2353 chunks"]
    CHUNK --> CACHE{"Vector for this sha256<br/>already in corpus/embeddings.npy?"}
    CACHE -- yes --> VEC["vectors.npy<br/>2353 × 1024 float32"]
    CACHE -- no --> EMB["Workers AI<br/>@cf/baai/bge-m3<br/>batches of 64"] --> VEC
    CHUNK --> FTS["fts5.db<br/>SQLite FTS5 (BM25)"]
    CHUNK --> MAN["manifest.json<br/>page_count, chunk_count"]

    VEC & FTS & MAN --> STAGE["corpus/index.staging"]
    STAGE --> GUARD{"pages ≥ 90%<br/>of the previous index?"}
    GUARD -- no --> KEEP["swap refused:<br/>previous index stays active"]
    GUARD -- yes --> SWAP["blue/green swap<br/>→ corpus/index"]
    SWAP --> IMG["Docker image<br/>(RUN python -m ingest --source=snapshot)"]
    IMG --> DEPLOY["wrangler deploy<br/>Cloudflare Containers"]

    CRON["GitHub Actions nightly<br/>03:00 UTC"] -.-> LIVE
```

### One question (runtime)

```mermaid
flowchart TD
    U["Support agent<br/>React UI"] -->|"POST /api/chat + JWT"| W["Cloudflare Worker"]
    W --> C["FastAPI in the container"]
    C --> AUTH{"JWT valid?<br/>rate limits / spend cap"}
    AUTH -- no --> E401["401 / 429"]
    AUTH -- yes --> PII["PII redaction<br/>regex + name dictionary<br/>→ [CLIENT_NAME]…"]
    PII --> INJ{"Looks like<br/>prompt injection?"}
    INJ -- yes --> REF["Refusal: injection_detected<br/>(no LLM call)"]
    INJ -- no --> Q["Retrieval query =<br/>question + previous question in the session"]

    Q --> EMBQ["bge-m3: query vector"]
    Q --> BM25["FTS5 BM25<br/>top-50"]
    EMBQ --> COS["cosine vs all 2353 chunks<br/>top-50 (numpy)"]
    COS & BM25 --> RRF["RRF fusion: Σ 1/(60+rank)<br/>top-5, ≤2 chunks per article"]
    COS --> TOP["top_cosine =<br/>max over the whole index"]

    TOP --> GATE{"top_cosine ≥ 0.6005?<br/>(calibrated on 24 questions)"}
    GATE -- no --> ABS["Abstention: out_of_corpus<br/>no LLM call, $0"]
    GATE -- yes --> LLM["LLM: gemma-4-26b<br/>system prompt + 5 chunks + history ≤6 turns<br/>SSE stream"]
    RRF --> LLM
    LLM -- "error before the first token" --> FB["fallback model: glm-4.7-flash<br/>(once)"]
    FB --> GRD
    LLM --> GRD{"Guardian:<br/>cited URL ∈ retrieved chunks?<br/>topic payments/permissions/tax?"}
    GRD -- "sensitive topic,<br/>no valid citation" --> ABS2["Abstention: sensitive_no_citation"]
    GRD -- "sensitive topic +<br/>valid citation" --> ADV["Answer + «not certain -<br/>verify in the article»"]
    GRD -- other topic --> ANS["Answer + Source: url"]

    ADV & ANS & ABS & ABS2 & REF --> D1[("D1: sessions, turns,<br/>traces, cost, events")]
    CB["Circuit breakers:<br/>Workers AI chat / embed, D1"] -.-> LLM
    CB -.-> EMBQ
    CB -.-> D1
```

---

## Run locally

> **No Cloudflare token? Just use the live demo.** The AI calls (the `bge-m3`
> question embedding + the chat answer) run on **Cloudflare Workers AI**, so a
> *local* run needs your **own** `CF_API_TOKEN` (a free Cloudflare account with
> Workers AI enabled) + `CF_ACCOUNT_ID`. Without a token, the easiest way to try
> it is the **live URL** in your browser:
> <https://taxdome-help-qa.alex-gribcov-engineer.workers.dev> (demo password by
> email). The deployed service runs the AI server-side, so you only need the
> password. (`python -m eval.run --base-url <live-url>` also points the *chat* at
> the deployed service, but its judge still calls Workers AI - so the full eval
> needs a token too.)

You need **Python 3.12, Node 24, Docker, git** (and [`uv`](https://docs.astral.sh/uv/) for the backend).

### Option A — one Docker container (UI + API together)

```bash
# web/dist is git-ignored - build the UI from the committed sources first
# (the same step scripts/deploy.sh and CI run before the image build).
(cd web && npm ci && npm run build)

docker build -f deploy/Dockerfile -t taxdome-help-qa:local .

docker run -d -p 8000:8000 \
  -e D1_LOCAL_PATH=/app/var/local.db \
  -e JWT_SECRET="$(openssl rand -hex 32)" \
  -e DEMO_PASSWORD="pick-a-password" \
  -e CF_API_TOKEN="<your-cloudflare-api-token>" \
  -e CF_ACCOUNT_ID="<your-cloudflare-account-id>" \
  taxdome-help-qa:local
```

Open <http://localhost:8000>, enter the password + your name, and chat.
The search index is **rebuilt offline into the image** from the committed corpus
+ embeddings cache (the index step needs no network; `npm ci` / `pip` do).
`D1_LOCAL_PATH` points at a SQLite template the image pre-initializes from
`deploy/migrations/0001_init.sql`, so sessions work out of the box.

### Option B — dev mode (hot reload)

```bash
cd backend && uv sync --extra dev          # backend deps -> backend/.venv
cd ../web && npm ci                        # UI deps
cd .. && python -m ingest --source=snapshot   # build the index from the committed corpus

# local session store: a SQLite file created from the committed schema (var/ is git-ignored)
mkdir -p var && sqlite3 var/local.db < deploy/migrations/0001_init.sql
export D1_LOCAL_PATH="$PWD/var/local.db"   # absolute, so it also resolves when uvicorn runs from backend/
```

No `sqlite3` CLI? Use the Python equivalent instead:
`python -c "import sqlite3; sqlite3.connect('var/local.db').executescript(open('deploy/migrations/0001_init.sql').read())"`.

Then run two terminals:

```bash
# terminal 1 — API on :8000
cd backend && uv run uvicorn taxdome_qa.main:app --reload --port 8000

# terminal 2 — UI dev server
cd web && npm run dev
```

Set these in your environment (never commit them):

| var | what |
|---|---|
| `JWT_SECRET` | random, ≥32 chars (signs login tokens) |
| `DEMO_PASSWORD` | the login password you'll type in the UI |
| `CF_API_TOKEN` | Cloudflare API token with **Workers AI** access (embeddings + chat) |
| `CF_ACCOUNT_ID` | your Cloudflare account id (the live demo uses `24c0c5d2ecde8cde81184fb7c97bc42a`) |
| `D1_LOCAL_PATH` | absolute path to the local SQLite file from the step above (e.g. `$PWD/var/local.db`) |

> **Local vs production storage.** With `D1_LOCAL_PATH` set, sessions, turns and
> traces live in that local SQLite file - ephemeral in the container (resets on
> rebuild) and git-ignored in dev. Production does **not** set `D1_LOCAL_PATH`;
> it uses **Cloudflare D1** (`D1_DATABASE_ID` in `deploy/wrangler.jsonc`).

<details>
<summary><b>How the search index is built (and the live crawl)</b></summary>

The corpus is ~694 help-center pages, committed as Markdown under `corpus/`.
`python -m ingest` chunks them (h1–h3, ~1800 chars), embeds each chunk with
Workers AI `bge-m3` (1024-d), and builds a hybrid index: SQLite **FTS5** (BM25)
+ a vector file (`corpus/embeddings.npy`) + `manifest.json`.

- `--source=snapshot` rebuilds **offline** from the committed corpus + embeddings
  cache. This is the reproducible path (no network if every chunk hash is cached).
- `--source=live` re-crawls help.taxdome.com with Playwright in Docker. The site
  sits behind a Cloudflare bot check, so from a datacenter IP it gets challenged
  and the ingest **falls back to the snapshot** with an alert. A real browser
  session on a residential IP can pass.

A rebuild that parses **<90%** of the previous non-empty articles is refused
(anomaly guard) — the previous index stays active.
</details>

<details>
<summary><b>Run the quality eval</b></summary>

```bash
python -m eval.run --local                 # in-process pipeline + live Workers AI
python -m eval.run --base-url https://<url>   # against a deployed service
```

60 gold questions (50 in-corpus + 10 out), judged by a fixed model (`glm-5.3`).
Gates: acceptable ≥85%, citation precision ≥90%, abstention ≥9/10, advisory
100% on sensitive topics. Exit 0 only if all gates hold. Reports land in
`docs/evidence/`. Needs the four env vars above.
</details>

---

## How deploy works

Everything runs on **Cloudflare**:

- a **Container** (the FastAPI app + the baked search index) behind a Worker,
- the React UI as **Workers Static Assets**,
- **D1** (SQLite) for sessions, traces, feedback, analytics.

**To redeploy: just push to `master`.** GitHub Actions
(`.github/workflows/deploy.yml`) builds the UI, applies D1 migrations, runs
`wrangler deploy`, and syncs the runtime secrets. Manual equivalent:

```bash
bash scripts/deploy.sh        # idempotent — safe to run twice
```

Logs: `npx wrangler tail --config deploy/wrangler.jsonc`.

<details>
<summary><b>One-time deploy setup (D1, secrets, first deploy)</b></summary>

Full commands are in [`docs/runbook.md`](docs/runbook.md) §4. In short:

1. Add GitHub repo secrets: `CF_API_TOKEN` (needs **Workers Scripts + Workers AI
   + D1 + Workers Containers** edit scope), `CF_ACCOUNT_ID`, `JWT_SECRET`,
   `DEMO_PASSWORD`.
2. `npx wrangler d1 create taxdome-help-qa` → paste the printed `database_id`
   into `deploy/wrangler.jsonc` (replaces `REPLACE_WITH_D1_DATABASE_ID`).
3. `npx wrangler d1 migrations apply taxdome-help-qa --remote --config deploy/wrangler.jsonc`
4. `npx wrangler secret put JWT_SECRET|DEMO_PASSWORD|CF_API_TOKEN --config deploy/wrangler.jsonc`
5. `bash scripts/deploy.sh && bash scripts/deploy.sh` (twice, to prove idempotency).

The container reads its secrets at start; rotate with `wrangler secret put` then
redeploy. First traffic after a fresh deploy takes a few seconds (cold start).
</details>

---

## Cron jobs

All times **UTC**. Defined in `deploy/wrangler.jsonc` (container) and
`.github/workflows/nightly.yml` (CI).

| schedule | job | what it does |
|---|---|---|
| `0 3 * * *` (03:00 daily) | **nightly index refresh** | re-crawl (best-effort) → snapshot fallback → redeploy. GitHub Actions, ≤15 min. |
| `15 3 * * *` (03:15 daily) | **retention** | DELETE rows older than 30 days (all six tables, FK-safe). |
| `55 7 * * 1-5` (07:55 Mon–Fri) | **pre-warm** | wake the container before business hours. |
| `*/5 8-19 * * 1-5` (every 5 min, 08:00–19:55 Mon–Fri) | **keep-warm** | ping `/health` so the container stays hot. |
| `0 20 * * 1-5` (20:00 Mon–Fri) | **end-of-day warm** | last warm ping of the business day. |

<details>
<summary><b>Why keep-warm? (cold start & scale-to-zero)</b></summary>

The container **scales to zero** after ~10 min idle (you pay only for awake
time). The first request after idle is a **cold start** (~5–9 s while the
container provisions; the index is already baked in, so it's fast). During
business hours the keep-warm cron pings `/health` every 5 min to keep it hot, so
real users get warm latency (first token < 1 s). Outside business hours it sleeps
and costs nothing.
</details>

---

## Rebuild the index on demand (the button)

GitHub → **Actions** → **"Rebuild RAG index (ingest + index)"** → **Run workflow**.
Pick a source:

- `live` — re-crawl help.taxdome.com (falls back to snapshot if challenged),
- `snapshot` — rebuild offline from the committed corpus (fast).

It rebuilds the index and redeploys, so the chatbot immediately uses the fresh
docs. (The nightly cron does the same thing automatically at 03:00.)

---

## Login & access

`POST /api/auth/login {password, agent_name}` → a JWT (24 h). Every chat/session
route requires it. Reviewers get the demo password **by email** — it is never
committed. Wrong password → a generic `401`.

---

## Deeper docs

| file | what |
|---|---|
| [`docs/runbook.md`](docs/runbook.md) | every command: rebuild → eval → deploy → evidence |
| [`docs/service.md`](docs/service.md) | architecture, API + SSE contract, models |
| [`docs/known-limits.md`](docs/known-limits.md) | conscious cuts & production gaps |
| [`proposal.md`](proposal.md) | the submission proposal (problem, requirements, how we verified) |
| [`docs/decision-log.md`](docs/decision-log.md) | architecture decisions D001–D024 |