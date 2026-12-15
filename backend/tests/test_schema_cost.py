import sqlite3
from pathlib import Path

MIGRATION = Path(__file__).resolve().parents[2] / "deploy" / "migrations" / "0001_init.sql"


def _db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.executescript(MIGRATION.read_text())
    return conn


def test_cost_columns_are_integer_micro_usd() -> None:
    conn = _db()
    for table in ("traces", "query_events"):
        cols = {row[1]: row for row in conn.execute(f"PRAGMA table_info({table})")}
        _, name, ctype, notnull, default, _ = cols["cost"]
        assert name == "cost"
        assert ctype.upper() == "INTEGER", (table, ctype)
        assert notnull == 1
        assert default == "0"


def test_cost_aggregate_is_exact() -> None:
    conn = _db()
    for i, cost in enumerate((100000, 200000, 300000, 1, 999999)):
        conn.execute(
            "INSERT INTO query_events (id, question_hash, cost, latency_ms) VALUES (?,?,?,?)",
            (f"q{i}", f"h{i}", cost, 10),
        )
    total, kind = conn.execute("SELECT SUM(cost), typeof(SUM(cost)) FROM query_events").fetchone()
    assert kind == "integer"
    assert total == 1600000
    assert total < 75000000  # $75 cap in micro-USD
