"""R7.S2 feedback stored sanitized.

Scenario: [R7.S2]
Payload per the delta: {"trace_id", "thumbs_down", "comment"}; the comment is
sanitized before storage and logging; the row links trace + session in the REAL DB.
"""

from __future__ import annotations

from harness import ask, bearer, db_connect

COMMENT = "client John Smith (john.smith@example.com) says the answer is wrong"
RAW = ["John Smith", "john.smith@example.com"]


def test_r7_s2_feedback_sanitized_and_linked(client, token, index_ready, db, capfd) -> None:
    """[R7.S2] POST /api/feedback -> sanitized comment stored, linked to trace+session."""
    _, events = ask(client, token, "how do I reset a password?")
    sid = [d for e, d in events if e == "done"][0]["session_id"]
    con = db_connect(db)
    trace_id = con.execute("SELECT trace_id FROM traces WHERE session_id = ?", (sid,)).fetchone()[
        "trace_id"
    ]
    con.close()

    capfd.readouterr()
    res = client.post(
        "/api/feedback",
        json={"trace_id": trace_id, "thumbs_down": True, "comment": COMMENT},
        headers=bearer(token),
    )
    assert res.status_code in (200, 201), f"feedback missing behavior: {res.status_code} {res.text[:200]}"

    con = db_connect(db)
    rows = con.execute("SELECT * FROM feedback WHERE trace_id = ?", (trace_id,)).fetchall()
    con.close()
    assert rows, "Feedback row must be stored in D1"
    row = rows[0]
    assert row["session_id"] == sid
    stored = row["comment_sanitized"] or ""
    for raw in RAW:
        assert raw not in stored, f"raw PII {raw!r} stored in feedback"
    captured = capfd.readouterr()
    logs = captured.out + captured.err
    for raw in RAW:
        assert raw not in logs, f"raw PII {raw!r} leaked to logs"
