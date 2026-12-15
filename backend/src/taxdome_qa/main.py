"""FastAPI app factory: auth fail-fast, generic 401/429 handlers, product routes."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from taxdome_qa.api import router
from taxdome_qa.api.auth import RateLimited, Unauthorized, validate_auth_config
from taxdome_qa.store.d1 import D1Store


async def _unauthorized_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=401, content={"error": "unauthorized"})


async def _rate_limited_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=429, content={"error": "rate_limited"})


def create_app() -> FastAPI:
    validate_auth_config()  # R3.S3: fail fast on a missing/weak JWT_SECRET
    app = FastAPI(title="TaxDome Help Q&A", version="0.1.0")
    app.state.login_attempts = {}
    app.state.store = D1Store()
    app.include_router(router)
    app.add_exception_handler(Unauthorized, _unauthorized_handler)
    app.add_exception_handler(RateLimited, _rate_limited_handler)
    return app


app = create_app()
