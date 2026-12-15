"""FastAPI app factory for the scaffold stub."""

from __future__ import annotations

from fastapi import FastAPI

from taxdome_qa.api import router


def create_app() -> FastAPI:
    app = FastAPI(title="TaxDome Help Q&A", version="0.1.0")
    app.include_router(router)
    return app


app = create_app()
