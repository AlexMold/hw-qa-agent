"""Unlocked: retention DELETE logic (R7.S3) - mixed timestamp formats + FK order."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from taxdome_qa.store.d1 import D1Store
from taxdome_qa.store.retention import RETENTION_TABLES, run_retention

REPO = Path(__file__).resolve().parents[2]


@pytest.fixture()
def db(tmp_path: Path) -> Path:
    path = tmp_path / "d1.db"
    con = sqlite3.connect(path)
    con.executescript((REPO / "deploy" / "migrations" / "0001_init.sql").read_text())
    con.commit()
    con.close()
    return path


def test_retention_mixed_formats_and_order(db: Path) -> None:
    con_store = D1Store(local_path=str(db))

    con = sqlite3.connect(db)
    # ISO-Z format (schema default) old + recent; SQLite datetime format old.
    con.execute(
        "INSERT INTO sessions (id, agent_id, created_at, last_active_at) "
        "VALUES ('old-iso', 'ann', '2020-01-01T00:00:00.000Z', '2020-01-01T00:00:00.000Z')"
    )
    con.execute(
        "INSERT INTO sessions (id, agent_id, created_at, last_active_at) "
        "VALUES ('old-sql', 'ann', datetime('now', '-31 days'), datetime('now', '-31 days'))"
    )
    con.execute(
        "INSERT INTO sessions (id, agent_id) VALUES ('recent', 'ann')"
    )
    con.execute(
        "INSERT INTO query_events (id, question_hash, cost, latency_ms, created_at) "
        "VALUES ('e-old', 'h', 5, 5, datetime('now', '-40 days'))"
    )
    con.commit()
    con.close()

    deleted = run_retention(con_store)
    assert set(deleted) == set(RETENTION_TABLES)
    assert deleted["sessions"] == 2
    assert deleted["query_events"] == 1
    remaining = con_store._query("SELECT id FROM sessions")
    assert [r["id"] for r in remaining] == ["recent"]


def test_retention_children_before_parents() -> None:
    # FK-safe order: spans/feedback/turns before traces before sessions.
    order = list(RETENTION_TABLES)
    assert order.index("spans") < order.index("traces")
    assert order.index("feedback") < order.index("traces")
    assert order.index("turns") < order.index("sessions")
    assert order.index("traces") < order.index("sessions")