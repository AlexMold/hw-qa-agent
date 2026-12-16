# Production image (task 13, D013): FastAPI + index baked at build time + built UI.
# Build context = repo root (wrangler images.base.build_context "..").
# Cold-start budget R6.S2 <=60 s: slim base, index preload at boot, tiktoken
# encoding baked in (no runtime download).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY backend/pyproject.toml ./backend/pyproject.toml
COPY backend/src ./backend/src
RUN pip install --no-cache-dir ./backend

# Bake the cl100k encoding so the history window never downloads at runtime.
ENV TIKTOKEN_CACHE_DIR=/app/.tiktoken
RUN python -c "import tiktoken; tiktoken.get_encoding('cl100k_base')"

# Rebuild the index offline from the committed corpus + embeddings cache
# (same command a reviewer runs: python -m ingest --source=snapshot).
COPY ingest ./ingest
COPY corpus ./corpus
RUN python -m ingest --source=snapshot

# Built UI (web/dist is produced by scripts/deploy.sh / CI before the image build).
COPY web/dist ./web/dist

ENV INDEX_DIR=/app/corpus/index \
    WEB_DIST=/app/web/dist

# Local-run convenience: a pre-initialized SQLite template so
# `docker run -e D1_LOCAL_PATH=/app/var/local.db` works out of the box.
# Production does NOT set D1_LOCAL_PATH - it uses Cloudflare D1 REST
# (D1_DATABASE_ID via deploy/wrangler.jsonc). No ENV D1_LOCAL_PATH here.
COPY deploy/migrations ./deploy/migrations
RUN python -c "import os, sqlite3; os.makedirs('/app/var', exist_ok=True); c = sqlite3.connect('/app/var/local.db'); c.executescript(open('deploy/migrations/0001_init.sql').read()); c.commit(); c.close()"

RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
CMD ["uvicorn", "taxdome_qa.main:app", "--host", "0.0.0.0", "--port", "8000"]