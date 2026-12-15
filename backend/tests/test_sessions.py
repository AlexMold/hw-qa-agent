"""Task 5 unit: D1Store local-SQLite backend - caps, atomic increment, scoped reads.

The locked behavioral suite (tests/backend/test_sessions.py) drives these through
HTTP; this exercises the store seam directly, including the turn-50 race.
"""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from taxdome_qa.store.d1 import D1Store

SCHEMA = Path(__file__).resolve().parents[2] / "deploy" / "migrations" / "0001_init.sql"


@pytest.fixture()
def store(tmp_path: Path) -> D1Store:
    db = tmp_path / "d1.db"
    con = sqlite3.connect(db)
    con.executescript(SCHEMA.read_text())
    con.commit()
    con.close()
    return D1Store(local_path=str(db))


def _age(store: D1Store, sid: str, days: int) -> None:
    assert store.local_path
    con = sqlite3.connect(store.local_path)
    con.execute(
        "UPDATE sessions SET last_active_at = datetime('now', ?) WHERE id = ?",
        (f"-{days} days", sid),
    )
    con.commit()
    con.close()


def test_admit_statuses(store: D1Store) -> None:
    store.create_session("s1", "ann")
    assert store.admit_turn("s1", "ann") == "ok"
    assert store.admit_turn("s1", "bob") == "forbidden"
    assert store.admit_turn("missing", "ann") == "not_found"


def test_session_full_at_50(store: D1Store) -> None:
    store.create_session("s2", "ann")
    for _ in range(50):
        assert store.admit_turn("s2", "ann") == "ok"
    assert store.admit_turn("s2", "ann") == "session_full"


def test_session_expired_after_7_idle_days(store: D1Store) -> None:
    store.create_session("s3", "ann")
    _age(store, "s3", 8)
    assert store.admit_turn("s3", "ann") == "session_expired"
    _age(store, "s3", 6)
    assert store.admit_turn("s3", "ann") == "ok"


def test_atomic_increment_race_at_49(store: D1Store) -> None:
    store.create_session("s4", "ann")
    for _ in range(49):
        store.admit_turn("s4", "ann")
    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(lambda _: store.admit_turn("s4", "ann"), range(2)))
    assert sorted(codes) == ["ok", "session_full"]
    sess = store.get_session("s4")
    assert sess is not None and sess["turn_count"] == 50


def test_turns_roundtrip_sanitized_only(store: D1Store) -> None:
    store.create_session("s5", "ann")
    store.admit_turn("s5", "ann")
    store.append_turn(
        "s5",
        {"id": "t1", "seq": 1, "question_sanitized": "q [EMAIL]", "answer": "a", "trace_id": "tr"},
    )
    turns = store.get_turns("s5")
    assert len(turns) == 1
    assert turns[0]["question_sanitized"] == "q [EMAIL]"
    assert turns[0]["trace_id"] == "tr"


def test_trace_feedback_event_rows(store: D1Store) -> None:
    store.create_session("s6", "ann")
    store.record_trace(
        {"trace_id": "tr6", "session_id": "s6", "agent_id": "ann", "outcome": "ok",
         "total_ms": 12, "cost": 1000}
    )
    store.record_span(
        {"id": "sp6", "trace_id": "tr6", "name": "retrieve", "start_ms": 0,
         "duration_ms": 5, "status": "ok"}
    )
    fid = store.add_feedback(
        {"id": "f6", "trace_id": "tr6", "session_id": "s6", "comment_sanitized": "[EMAIL]"}
    )
    assert fid == "f6"
    store.add_event({"id": "e6", "question_hash": "h6", "latency_ms": 12, "cost": 1000})
    assert store.local_path
    con = sqlite3.connect(store.local_path)
    assert con.execute("SELECT COUNT(*) FROM traces").fetchone()[0] == 1
    assert con.execute("SELECT COUNT(*) FROM spans").fetchone()[0] == 1
    assert con.execute("SELECT COUNT(*) FROM feedback").fetchone()[0] == 1
    assert con.execute("SELECT SUM(cost) FROM query_events").fetchone()[0] == 1000
    con.close()
