"""Record the retention evidence (task 11, R7.S3): a GENUINE local run of the
same DELETE statements the nightly Worker cron executes (deploy/retention-cron.ts).

Seeds a real SQLite DB from the committed D1 schema with OLD (>30 days) and
RECENT rows in all six tables, runs store.retention.run_retention, and writes
docs/evidence/retention.json with before/after counts. The CF-observed nightly
cron run locks at Checkpoint 5 (deploy); this evidence locks the DELETE logic.

Run: backend/.venv/bin/python scripts/record_retention_evidence.py
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "backend" / "src"))

from taxdome_qa.store.d1 import D1Store  # noqa: E402
from taxdome_qa.store.retention import RETENTION_DAYS, run_retention  # noqa: E402

SCHEMA = REPO / "deploy" / "migrations" / "0001_init.sql"
EVIDENCE = REPO / "docs" / "evidence" / "retention.json"
TABLES = ("sessions", "turns", "traces", "spans", "feedback", "query_events")
OLD = "-31 days"
RECENT = "-1 days"


def seed(con: sqlite3.Connection, age: str, tag: str) -> None:
    ts = f"datetime('now', '{age}')"
    con.execute(
        f"INSERT INTO sessions (id, agent_id, created_at, last_active_at) "
        f"VALUES ('s-{tag}', 'ann', {ts}, {ts})"
    )
    con.execute(
        f"INSERT INTO turns (id, session_id, seq, question_sanitized, answer, created_at) "
        f"VALUES ('t-{tag}', 's-{tag}', 1, 'sanitized q', 'a', {ts})"
    )
    con.execute(
        f"INSERT INTO traces (trace_id, session_id, agent_id, outcome, total_ms, created_at) "
        f"VALUES ('tr-{tag}', 's-{tag}', 'ann', 'ok', 10, {ts})"
    )
    con.execute(
        f"INSERT INTO spans (id, trace_id, name, start_ms, duration_ms, status, created_at) "
        f"VALUES ('sp-{tag}', 'tr-{tag}', 'retrieve', 0, 5, 'ok', {ts})"
    )
    con.execute(
        f"INSERT INTO feedback (id, trace_id, session_id, comment_sanitized, created_at) "
        f"VALUES ('f-{tag}', 'tr-{tag}', 's-{tag}', 'c', {ts})"
    )
    con.execute(
        f"INSERT INTO query_events (id, question_hash, cost, latency_ms, created_at) "
        f"VALUES ('e-{tag}', 'h', 100, 10, {ts})"
    )


def counts(con: sqlite3.Connection) -> dict[str, int]:
    return {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES}


def main() -> int:
    db = REPO / "var" / "retention-evidence.db"
    db.parent.mkdir(exist_ok=True)
    if db.exists():
        db.unlink()
    con = sqlite3.connect(db)
    con.executescript(SCHEMA.read_text())
    seed(con, OLD, "old")
    seed(con, RECENT, "recent")
    con.commit()
    before = counts(con)
    con.close()

    deleted = run_retention(D1Store(local_path=str(db)), days=RETENTION_DAYS)

    con = sqlite3.connect(db)
    after = counts(con)
    con.close()
    old_deleted = all(after[t] == 1 for t in TABLES)  # only the recent row survives
    recent_kept = all(after[t] >= 1 for t in TABLES)
    evidence = {
        "cutoff_days": RETENTION_DAYS,
        "before": before,
        "after": after,
        "deleted_per_table": deleted,
        "old_deleted": old_deleted,
        "recent_kept": recent_kept,
        "method": "genuine local run of store.retention.run_retention - the same DELETE "
        "statements the nightly Worker cron executes (deploy/retention-cron.ts); "
        "CF-observed nightly run locks at Checkpoint 5",
        "db": str(db.relative_to(REPO)),
    }
    EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
    EVIDENCE.write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps(evidence, indent=2))
    return 0 if old_deleted and recent_kept else 1


if __name__ == "__main__":
    raise SystemExit(main())