"""Locked-suite fixtures: real SQLite store, mock Workers AI boundary, app client.

Backend tests invoke the real FastAPI app (HTTP handler/router) against a REAL
local SQLite database created from deploy/migrations/0001_init.sql. Only the
external Workers AI HTTP boundary is mocked (allowed third-party boundary).
"""

from __future__ import annotations

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from harness import (  # noqa: E402
    CHAT_MODEL,
    FALLBACK_MODEL,
    INDEX_DIR,
    REPO,
    TEST_JWT_SECRET,
    TEST_PASSWORD,
    VENV_PY,
    MockWorkersAI,
    make_db,
)


@pytest.fixture(scope="session")
def repo() -> Path:
    return REPO


@pytest.fixture(scope="session")
def index_ready() -> dict | None:
    """Ensure the rebuilt index exists (R1.S1 owns the rebuild assertions).

    RED validity: never fails the fixture. Before ingest exists the tests fail
    on the missing HTTP/CLI behavior itself (501 stub / missing artifact), not
    on a boot or import error. At GREEN the index exists from Checkpoint 1.
    """
    manifest = INDEX_DIR / "manifest.json"
    if not manifest.exists():
        env = {k: v for k, v in os.environ.items() if "API" not in k and "TOKEN" not in k}
        try:
            subprocess.run(
                [str(VENV_PY), "-m", "ingest", "--source=snapshot"],
                cwd=REPO,
                env=env,
                capture_output=True,
                text=True,
                timeout=55,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
    if manifest.exists():
        return json.loads(manifest.read_text())
    return None


@pytest.fixture()
def db(tmp_path: Path) -> Path:
    return make_db(tmp_path / "d1.db")


@pytest.fixture()
def mock_ai() -> MockWorkersAI:
    mock = MockWorkersAI().start()
    yield mock
    mock.stop()


@pytest.fixture()
def client(db: Path, mock_ai: MockWorkersAI, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("JWT_SECRET", TEST_JWT_SECRET)
    monkeypatch.setenv("DEMO_PASSWORD", TEST_PASSWORD)
    monkeypatch.setenv("CHAT_MODEL", CHAT_MODEL)
    monkeypatch.setenv("CHAT_FALLBACK_MODEL", FALLBACK_MODEL)
    monkeypatch.setenv("WORKERS_AI_BASE_URL", mock_ai.url)
    monkeypatch.setenv("WORKERS_AI_API_TOKEN", "test-token")
    monkeypatch.setenv("CF_ACCOUNT_ID", "test-account")
    monkeypatch.setenv("D1_LOCAL_PATH", str(db))
    monkeypatch.setenv("BREAKER_COOLDOWN_SECONDS", "1")
    import taxdome_qa.main as main

    importlib.reload(main)
    return TestClient(main.create_app())


@pytest.fixture()
def login(client: TestClient):
    from harness import do_login

    def _login(agent: str = "ann") -> str:
        return do_login(client, agent)

    return _login


@pytest.fixture()
def token(client: TestClient) -> str | None:
    """Lenient at RED: if login is still the 501 stub, return None so the test
    fails on its own behavior assertion (not on a fixture error)."""
    res = client.post(
        "/api/auth/login", json={"password": TEST_PASSWORD, "agent_name": "ann"}
    )
    if res.status_code != 200:
        return None
    return res.json()["token"]
