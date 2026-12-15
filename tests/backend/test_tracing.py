"""R7.S1 trace per turn: D1 Trace+Spans and the structured stdout JSON line.

Scenario: [R7.S1]
The store is the REAL local SQLite DB; stdout is captured at the fd level.
"""

from __future__ import annotations

import json

from harness import ask, db_connect

REQUIRED_SPANS = {"sanitize", "retrieve", "gate", "answer", "guard", "store"}


def test_r7_s1_trace_and_spans_written(client, token, index_ready, db, capfd) -> None:
    """[R7.S1] completed turn -> Trace(trace_id, session_id, agentId, outcome,
    total_ms, cost, created_at) + Spans(sanitize/retrieve/gate/answer/guard/store,
    each created_at) in D1, and a sanitized structured JSON line on stdout."""
    capfd.readouterr()
    question = "how do I reset a password?"
    _, events = ask(client, token, question)
    done = [d for e, d in events if e == "done"][0]
    sid = done["session_id"]

    con = db_connect(db)
    traces = con.execute("SELECT * FROM traces WHERE session_id = ?", (sid,)).fetchall()
    assert traces, "Trace row must be written to D1"
    tr = traces[0]
    for field in ("trace_id", "session_id", "agent_id", "outcome", "total_ms", "cost", "created_at"):
        assert tr[field] is not None, f"Trace field {field} missing"
    assert tr["agent_id"] == "ann"
    spans = con.execute("SELECT * FROM spans WHERE trace_id = ?", (tr["trace_id"],)).fetchall()
    con.close()
    names = {s["name"] for s in spans}
    assert REQUIRED_SPANS <= names, f"missing spans: {REQUIRED_SPANS - names}"
    assert all(s["created_at"] for s in spans), "every span needs created_at"

    logs = capfd.readouterr().out
    trace_lines = []
    for line in logs.splitlines():
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "trace_id" in obj:
            trace_lines.append(obj)
    assert trace_lines, "a structured JSON trace line must go to stdout"
    obj = trace_lines[-1]
    assert obj.get("session_id") == sid
    assert obj.get("agentId") == "ann" or obj.get("agent_id") == "ann"
    for field in ("outcome", "total_ms", "cost", "created_at"):
        assert field in obj, f"stdout trace missing {field}"
    assert question not in logs, "raw question text must not appear in stdout"
