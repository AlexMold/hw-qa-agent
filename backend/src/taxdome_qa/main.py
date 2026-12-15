"""FastAPI app factory: auth fail-fast, generic 401/429 handlers, product routes."""

from __future__ import annotations

import asyncio
import logging
import os
import sys
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from taxdome_qa.api import router
from taxdome_qa.api.auth import RateLimited, Unauthorized, validate_auth_config
from taxdome_qa.api.limits import MAX_IN_FLIGHT, TokenBucket
from taxdome_qa.api.spend import SpendGuard
from taxdome_qa.llm.workers_ai import DEFAULT_CHAT_MODEL, DEFAULT_FALLBACK_MODEL, WorkersAI
from taxdome_qa.rag.breaker import (
    Breakers,
    CircuitBreaker,
    GuardedChat,
    GuardedEmbedder,
    GuardedStore,
)
from taxdome_qa.rag.pipeline import DEFAULT_THRESHOLD, Pipeline
from taxdome_qa.rag.sanitize import PIIFilter
from taxdome_qa.retrieval.hybrid import HybridSearcher
from taxdome_qa.store.d1 import D1Store


async def _unauthorized_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=401, content={"error": "unauthorized"})


async def _rate_limited_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=429, content={"error": "rate_limited"})


def _install_log_filter() -> None:
    """I2 defense in depth: PII redaction on every log handler (questions are never logged raw)."""
    root = logging.getLogger()
    if not root.handlers:
        root.addHandler(logging.StreamHandler(sys.stdout))
    names = ("uvicorn", "uvicorn.error", "uvicorn.access")
    loggers = [root, *(logging.getLogger(n) for n in names)]
    for logger in loggers:
        for handler in logger.handlers:
            if not any(isinstance(f, PIIFilter) for f in handler.filters):
                handler.addFilter(PIIFilter())


def create_app() -> FastAPI:
    validate_auth_config()  # R3.S3: fail fast on a missing/weak JWT_SECRET
    app = FastAPI(title="TaxDome Help Q&A", version="0.1.0")
    app.state.login_attempts = {}
    app.state.bucket = TokenBucket()
    app.state.semaphore = asyncio.Semaphore(MAX_IN_FLIGHT)
    breakers = Breakers(
        chat=CircuitBreaker("chat"),
        embeddings=CircuitBreaker("embeddings"),
        d1=CircuitBreaker("d1"),
    )
    store = GuardedStore(D1Store(), breakers.d1)
    app.state.store = store
    app.state.spend = SpendGuard(store)
    workers_ai = WorkersAI()
    index_dir = Path(
        os.environ.get("INDEX_DIR") or Path(__file__).resolve().parents[3] / "corpus" / "index"
    )
    searcher = HybridSearcher(index_dir, GuardedEmbedder(workers_ai, breakers.embeddings))
    try:
        searcher.preload()  # index load at boot (R6.S2 cold-start budget)
    except Exception:  # noqa: BLE001 - index absent until ingest; lazy load on first search
        pass
    app.state.pipeline = Pipeline(
        searcher=searcher,
        chat=GuardedChat(workers_ai, breakers.chat),
        store=store,
        primary_model=os.environ.get("CHAT_MODEL", DEFAULT_CHAT_MODEL),
        fallback_model=os.environ.get("CHAT_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL),
        threshold=float(os.environ.get("ABSTENTION_THRESHOLD", str(DEFAULT_THRESHOLD))),
        breakers=breakers,
    )
    _install_log_filter()
    app.include_router(router)
    app.add_exception_handler(Unauthorized, _unauthorized_handler)
    app.add_exception_handler(RateLimited, _rate_limited_handler)
    # Built UI (task 13): served by the container locally; in production the
    # Worker serves the same files as Static Assets and only proxies /api + /health.
    web_dist = Path(
        os.environ.get("WEB_DIST") or Path(__file__).resolve().parents[3] / "web" / "dist"
    )
    if web_dist.is_dir():
        app.mount("/", StaticFiles(directory=web_dist, html=True), name="ui")
    return app


app = create_app()
