"""D1 store adapter (task 5, D016): Session/Trace/Feedback/Event stores.

Two backends, one SQL surface:
- ``D1_LOCAL_PATH`` set -> local SQLite file (locked tests: real DB created from
  deploy/migrations/0001_init.sql; dev: ``wrangler d1 --local`` / miniflare state).
- otherwise -> Cloudflare D1 REST query API (production; D1_DATABASE_ID +
  CF_API_TOKEN / CLOUDFLARE_API_TOKEN from the environment).

Caps (D023): <=50 turns, idle <=7 days, enforced inside one atomic UPDATE so two
concurrent posts at turn 50 cannot both succeed.
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Sequence
from typing import Any

import httpx

DEFAULT_BASE = "https://api.cloudflare.com/client/v4"
MAX_TURNS = 50
IDLE_DAYS = 7


class D1Error(RuntimeError):
    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class D1Store:
    def __init__(
        self,
        local_path: str | None = None,
        base_url: str | None = None,
        account_id: str | None = None,
        database_id: str | None = None,
        token: str | None = None,
    ) -> None:
        self.local_path = local_path if local_path is not None else os.environ.get("D1_LOCAL_PATH")
        self.base = (base_url or os.environ.get("WORKERS_AI_BASE_URL") or DEFAULT_BASE).rstrip("/")
        self.account = (
            account_id
            or os.environ.get("CF_ACCOUNT_ID")
            or os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
        )
        self.database_id = database_id or os.environ.get("D1_DATABASE_ID", "")
        self.token = (
            token
            or os.environ.get("WORKERS_AI_API_TOKEN")
            or os.environ.get("CF_API_TOKEN")
            or os.environ.get("CLOUDFLARE_API_TOKEN", "")
        )

    # ------------------------------------------------------------- backend seam
    def _query(self, sql: str, params: Sequence[Any] = ()) -> list[dict[str, Any]]:
        if self.local_path:
            con = sqlite3.connect(self.local_path, timeout=10)
            con.row_factory = sqlite3.Row
            try:
                return [dict(r) for r in con.execute(sql, params)]
            finally:
                con.close()
        rows: list[dict[str, Any]] = self._rest(sql, params).get("results", [])
        return rows

    def _write(self, sql: str, params: Sequence[Any] = ()) -> int:
        if self.local_path:
            con = sqlite3.connect(self.local_path, timeout=10)
            try:
                cur = con.execute(sql, params)
                con.commit()
                return cur.rowcount
            finally:
                con.close()
        return int(self._rest(sql, params).get("meta", {}).get("changes", 0))

    def _rest(self, sql: str, params: Sequence[Any]) -> dict[str, Any]:
        if not self.database_id:
            raise D1Error("D1_DATABASE_ID is not set (and D1_LOCAL_PATH is unset)")
        url = f"{self.base}/accounts/{self.account}/d1/database/{self.database_id}/query"
        resp = httpx.post(
            url,
            json={"sql": sql, "params": list(params)},
            headers={"Authorization": f"Bearer {self.token}"},
            timeout=30,
        )
        if resp.status_code != 200:
            raise D1Error(f"D1 REST HTTP {resp.status_code}", status=resp.status_code)
        body = resp.json()
        if not body.get("success") or not body.get("result"):
            raise D1Error(f"D1 REST failed: {str(body.get('errors'))[:200]}")
        result: dict[str, Any] = body["result"][0]
        return result

    # ------------------------------------------------------------- SessionStore
    def get_session(self, session_id: str) -> dict[str, Any] | None:
        rows = self._query("SELECT * FROM sessions WHERE id = ?", (session_id,))
        return rows[0] if rows else None

    def create_session(self, session_id: str, agent_id: str) -> None:
        self._write("INSERT INTO sessions (id, agent_id) VALUES (?, ?)", (session_id, agent_id))

    def admit_turn(self, session_id: str, agent_id: str) -> str:
        changed = self._write(
            "UPDATE sessions SET turn_count = turn_count + 1, "
            "last_active_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') "
            "WHERE id = ? AND agent_id = ? AND turn_count < ? "
            "AND julianday(last_active_at) >= julianday('now') - ?",
            (session_id, agent_id, MAX_TURNS, IDLE_DAYS),
        )
        if changed:
            return "ok"
        sess = self.get_session(session_id)
        if sess is None:
            return "not_found"
        if sess["agent_id"] != agent_id:
            return "forbidden"
        if int(sess["turn_count"]) >= MAX_TURNS:
            return "session_full"
        return "session_expired"

    def get_turns(self, session_id: str) -> list[dict[str, Any]]:
        return self._query(
            "SELECT * FROM turns WHERE session_id = ? ORDER BY seq", (session_id,)
        )

    def append_turn(self, session_id: str, turn: dict[str, Any]) -> None:
        self._write(
            "INSERT INTO turns (id, session_id, seq, question_sanitized, answer, trace_id) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                turn["id"],
                session_id,
                turn["seq"],
                turn["question_sanitized"],
                turn["answer"],
                turn.get("trace_id"),
            ),
        )

    # -------------------------------------------------------------- TraceStore
    def get_trace(self, trace_id: str) -> dict[str, Any] | None:
        rows = self._query("SELECT * FROM traces WHERE trace_id = ?", (trace_id,))
        return rows[0] if rows else None

    def record_trace(self, trace: dict[str, Any]) -> None:
        self._write(
            "INSERT INTO traces (trace_id, session_id, agent_id, outcome, total_ms, cost) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                trace["trace_id"],
                trace["session_id"],
                trace["agent_id"],
                trace["outcome"],
                trace["total_ms"],
                trace.get("cost", 0),
            ),
        )

    def record_span(self, span: dict[str, Any]) -> None:
        self._write(
            "INSERT INTO spans (id, trace_id, name, start_ms, duration_ms, attrs_json, status) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                span["id"],
                span["trace_id"],
                span["name"],
                span["start_ms"],
                span["duration_ms"],
                span.get("attrs_json"),
                span["status"],
            ),
        )

    # ----------------------------------------------------------- FeedbackStore
    def add_feedback(self, feedback: dict[str, Any]) -> str:
        fid = str(feedback["id"])
        self._write(
            "INSERT INTO feedback (id, trace_id, session_id, comment_sanitized) "
            "VALUES (?, ?, ?, ?)",
            (fid, feedback["trace_id"], feedback["session_id"], feedback.get("comment_sanitized")),
        )
        return fid

    # -------------------------------------------------------------- EventStore
    def mtd_spend(self) -> int:
        """MTD spend = SUM(query_events.cost), INTEGER micro-USD (D020/D024).

        substr(created_at,1,7) matches both D1 ISO timestamps and SQLite
        datetime('now') strings; strftime('%Y-%m','now') is UTC.
        """
        rows = self._query(
            "SELECT COALESCE(SUM(cost), 0) AS total FROM query_events "
            "WHERE substr(created_at, 1, 7) = strftime('%Y-%m', 'now')"
        )
        return int(rows[0]["total"]) if rows else 0

    def add_event(self, event: dict[str, Any]) -> None:
        self._write(
            "INSERT INTO query_events "
            "(id, question_hash, topics, abstained, top_score, cited_urls, cost, latency_ms) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                event["id"],
                event["question_hash"],
                event.get("topics"),
                event.get("abstained", 0),
                event.get("top_score"),
                event.get("cited_urls"),
                event.get("cost", 0),
                event["latency_ms"],
            ),
        )
