"""Unlocked: feedback owner scope + unknown trace (R7.S2 guard beyond the locked happy path).

Self-contained (backend/tests has no locked-harness fixtures): real SQLite DB
from the committed schema + real app, mock-free (no chat call needed).
"""

from __future__ import annotations

import importlib
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO = Path(__file__).resolve().parents[2]
SCHEMA = REPO / "deploy" / "migrations" / "0001_init.sql"
SECRET = "feedback-scope-test-secret-0123456789abcdef"
PASSWORD = "feedback-scope-password"


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db = tmp_path / "d1.db"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA.read_text())
    # One trace owned by ann, one by bob (direct seed; no chat call needed).
    con.execute("INSERT INTO sessions (id, agent_id) VALUES ('s-ann', 'ann')")
    con.execute("INSERT INTO sessions (id, agent_id) VALUES ('s-bob', 'bob')")
    con.execute(
        "INSERT INTO traces (trace_id, session_id, agent_id, outcome, total_ms) "
        "VALUES ('tr-ann', 's-ann', 'ann', 'ok', 10)"
    )
    con.commit()
    con.close()
    monkeypatch.setenv("JWT_SECRET", SECRET)
    monkeypatch.setenv("DEMO_PASSWORD", PASSWORD)
    monkeypatch.setenv("D1_LOCAL_PATH", str(db))
    import taxdome_qa.main as main

    importlib.reload(main)
    return TestClient(main.create_app())


def _login(client: TestClient, agent: str) -> dict[str, str]:
    res = client.post("/api/auth/login", json={"password": PASSWORD, "agent_name": agent})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['token']}"}


def test_feedback_unknown_trace_404(client: TestClient) -> None:
    res = client.post(
        "/api/feedback",
        json={"trace_id": "no-such-trace", "thumbs_down": True, "comment": "x"},
        headers=_login(client, "ann"),
    )
    assert res.status_code == 404


def test_feedback_cross_agent_403(client: TestClient) -> None:
    res = client.post(
        "/api/feedback",
        json={"trace_id": "tr-ann", "thumbs_down": True, "comment": "not mine"},
        headers=_login(client, "bob"),
    )
    assert res.status_code == 403


def test_feedback_owner_stores_sanitized(client: TestClient, tmp_path: Path) -> None:
    res = client.post(
        "/api/feedback",
        json={
            "trace_id": "tr-ann",
            "thumbs_down": True,
            "comment": "client John Smith (john.smith@example.com) says it is wrong",
        },
        headers=_login(client, "ann"),
    )
    assert res.status_code == 201
    con = sqlite3.connect(tmp_path / "d1.db")
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM feedback WHERE trace_id = 'tr-ann'").fetchone()
    con.close()
    assert row["session_id"] == "s-ann"
    assert "John Smith" not in row["comment_sanitized"]
    assert "john.smith@example.com" not in row["comment_sanitized"]


def test_feedback_requires_auth(client: TestClient) -> None:
    res = client.post("/api/feedback", json={"trace_id": "t", "thumbs_down": True})
    assert res.status_code == 401
    assert res.json() == {"error": "unauthorized"}