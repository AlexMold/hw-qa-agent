"""R4 server-side sessions (D016) + invariant I5 (agent-scoped read).

Scenarios: [R4.S1] [R4.S2] [R4.S3]
Invariant I5: a Session is readable only by its owning agentId (cross-agent -> 403).
The store is the REAL local SQLite DB (D1_LOCAL_PATH seam, schema 0001_init.sql).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from harness import ask, bearer, db_connect, do_login, seed_session


def test_r4_s1_create_persist_agent_scoped_reload(client, token, index_ready, db) -> None:
    """[R4.S1] chat creates Session+Turn in the store; GET reloads turns for the owner."""
    res, events = ask(client, token, "how do I reset a password?")
    done = [d for e, d in events if e == "done"]
    assert done, f"no done event: {events}"
    sid = done[0]["session_id"]
    assert sid

    con = db_connect(db)
    sess = con.execute("SELECT * FROM sessions WHERE id = ?", (sid,)).fetchone()
    turns = con.execute("SELECT * FROM turns WHERE session_id = ?", (sid,)).fetchall()
    con.close()
    assert sess is not None, "Session row must be stored"
    assert sess["agent_id"] == "ann"
    assert len(turns) >= 1, "Turn row must be stored"

    got = client.get(f"/api/sessions/{sid}", headers=bearer(token))
    assert got.status_code == 200, f"reload missing behavior: {got.status_code}"
    body = got.json()
    assert body["id"] == sid
    assert len(body["turns"]) >= 1
    assert body["turns"][0]["question_sanitized"]


def test_r4_s2_followup_context(client, token, index_ready, mock_ai, db) -> None:
    """[R4.S2] turn appends; history = last 6 turns <=1500 tokens; retrieval query =
    current sanitized question + previous sanitized question."""
    _, ev1 = ask(client, token, "how do I reset a password?")
    sid = [d for e, d in ev1 if e == "done"][0]["session_id"]
    _, ev2 = ask(client, token, "what about two-factor authentication?", sid)
    done2 = [d for e, d in ev2 if e == "done"][0]
    assert done2["session_id"] == sid

    con = db_connect(db)
    n = con.execute("SELECT COUNT(*) c FROM turns WHERE session_id = ?", (sid,)).fetchone()["c"]
    con.close()
    assert n == 2, "follow-up Turn must append"

    # retrieval query = current + previous SANITIZED question (observed at the embed boundary)
    embed_text = " ".join(mock_ai.embed_calls[-1]["body"].get("text", []))
    assert "two-factor" in embed_text
    assert "reset a password" in embed_text, "previous sanitized question must be concatenated"

    # history window: seed 8 short turns -> at most the last 6 reach the LLM
    seed_session(db, "s-history", "ann", turn_count=8)
    mock_ai.chat_calls.clear()
    ask(client, token, "and how do I export data?", "s-history")
    messages = mock_ai.chat_calls[-1]["body"]["messages"]
    prior_user = [m for m in messages if m.get("role") == "user"][:-1]
    assert len(prior_user) <= 6, f"history window must be last 6 turns, got {len(prior_user)}"
    assert any("seeded question 7" in m["content"] for m in prior_user), "most recent turn kept"

    # 1500-token cap: 6 long turns (~650 tokens each) cannot all fit -> truncation
    seed_session(db, "s-long", "ann", turn_count=6, long_answers=True)
    mock_ai.chat_calls.clear()
    ask(client, token, "short follow-up question", "s-long")
    messages = mock_ai.chat_calls[-1]["body"]["messages"]
    prior_user = [m for m in messages if m.get("role") == "user"][:-1]
    assert len(prior_user) < 6, "6 long turns exceed 1500 tokens and must be truncated"


def test_r4_s3_session_full(client, token, index_ready, db) -> None:
    """[R4.S3] > 50 turns -> 422 session_full."""
    seed_session(db, "s-full", "ann", turn_count=50)
    res = client.post(
        "/api/chat",
        json={"question": "one more question", "session_id": "s-full"},
        headers=bearer(token),
    )
    assert res.status_code == 422, f"expected 422, got {res.status_code}"
    assert "session_full" in res.text


def test_r4_s3_session_expired(client, token, index_ready, db) -> None:
    """[R4.S3] idle > 7 days -> 422 session_expired."""
    seed_session(db, "s-idle", "ann", turn_count=1, idle_days=8)
    res = client.post(
        "/api/chat",
        json={"question": "still there?", "session_id": "s-idle"},
        headers=bearer(token),
    )
    assert res.status_code == 422, f"expected 422, got {res.status_code}"
    assert "session_expired" in res.text


def test_r4_s3_invalid_question(client, token, index_ready) -> None:
    """[R4.S3] empty or > 2000 chars -> 422 invalid_question."""
    for q in ("", "x" * 2001):
        res = client.post("/api/chat", json={"question": q}, headers=bearer(token))
        assert res.status_code == 422, f"expected 422 for len={len(q)}, got {res.status_code}"
        assert "invalid_question" in res.text


def test_r4_s3_atomic_turn_increment(client, token, index_ready, db) -> None:
    """[R4.S3] two concurrent posts at turn 50: exactly one succeeds (atomic increment)."""
    seed_session(db, "s-race", "ann", turn_count=49)

    def post() -> int:
        res = client.post(
            "/api/chat",
            json={"question": "race question", "session_id": "s-race"},
            headers=bearer(token),
        )
        return res.status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        codes = list(pool.map(lambda _: post(), range(2)))
    assert sorted(codes) == [200, 422], f"exactly one winner at turn 50, got {codes}"
    con = db_connect(db)
    count = con.execute("SELECT turn_count FROM sessions WHERE id = 's-race'").fetchone()[0]
    con.close()
    assert count == 50


def test_i5_cross_agent_read_forbidden(client, login, index_ready) -> None:
    """Invariant I5: cross-agent GET /api/sessions/{id} -> 403."""
    ann = do_login(client, "ann")
    _, events = ask(client, ann, "how do I reset a password?")
    sid = [d for e, d in events if e == "done"][0]["session_id"]
    bob = do_login(client, "bob")
    res = client.get(f"/api/sessions/{sid}", headers=bearer(bob))
    assert res.status_code == 403, f"cross-agent read must be 403, got {res.status_code}"


def test_i1_agentid_only_from_verified_claims(client, login, index_ready) -> None:
    """Invariant I1: a client-supplied agent id is ignored; scope = JWT agentId."""
    token = do_login(client, "ann")
    res = client.post(
        "/api/chat",
        json={"question": "how do I reset a password?", "agent_id": "mallory"},
        headers=bearer(token),
    )
    assert res.status_code == 200, f"chat missing behavior: {res.status_code}"
    from harness import parse_sse

    events = parse_sse(res.text)
    done = [d for e, d in events if e == "done"]
    assert done, f"no done event: {events}"
    sid = done[0]["session_id"]
    got = client.get(f"/api/sessions/{sid}", headers=bearer(token))
    assert got.status_code == 200
    assert got.json()["agent_id"] == "ann", "client-supplied agent_id must be ignored"
