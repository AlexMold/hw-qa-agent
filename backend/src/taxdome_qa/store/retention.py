"""30-day retention (task 11, R7.S3): DELETE by created_at from all six tables.

The nightly Worker cron (deploy/retention-cron.ts) executes the SAME statements
against the D1 binding; this module is the Python side (local store seam +
evidence recording). Children are deleted before parents (FK order):
spans/feedback/turns -> traces -> sessions; query_events is independent.
"""

from __future__ import annotations

from taxdome_qa.store.d1 import D1Store

RETENTION_DAYS = 30
# FK-safe order: spans and feedback reference traces; turns and traces reference
# sessions. query_events has no FK.
RETENTION_TABLES = ("spans", "feedback", "turns", "traces", "query_events", "sessions")


def retention_sql(table: str) -> str:
    """One DELETE statement; julianday parses both ISO-Z and SQLite datetime strings."""
    return f"DELETE FROM {table} WHERE julianday(created_at) < julianday('now', ?)"


def run_retention(store: D1Store, days: int = RETENTION_DAYS) -> dict[str, int]:
    """Delete rows older than `days` from every table; return per-table delete counts."""
    modifier = f"-{int(days)} days"
    return {table: store._write(retention_sql(table), (modifier,)) for table in RETENTION_TABLES}