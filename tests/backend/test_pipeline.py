"""R5 grounded answer pipeline: streaming, abstention, fallback, fail-safe.

Scenarios: [R5.S1] [R5.S2] [R5.S6]
Invariant I3: every Answer Citation canonicalized URL is a member of the
retrieved chunk URL set (hallucinated URLs stripped, variants canonicalized).
Workers AI is the mocked external boundary; retrieval runs against the REAL
rebuilt index; the store is the REAL local SQLite DB.
"""

from __future__ import annotations

import json

from harness import (
    CHAT_MODEL,
    FALLBACK_MODEL,
    ask,
    chunk0_url,
    db_connect,
    event_names,
)


def test_r5_s1_grounded_streamed_answer(client, token, index_ready, mock_ai) -> None:
    """[R5.S1] sources event right after retrieval, then tokens; steps; <=600 tokens;
    >=1 citation whose canonicalized URL is in the retrieved set."""
    url = chunk0_url()
    res, events = ask(client, token, "how do I reset a password?")
    names = event_names(events)
    assert "sources" in names and "token" in names, f"missing SSE events: {names}"
    assert names.index("sources") < names.index("token"), "sources must precede tokens"
    sources = [d for e, d in events if e == "sources"][0]
    retrieved = sources.get("urls") or [c["url"] for c in sources.get("citations", [])]
    assert url in retrieved, f"top-cosine chunk must be retrieved: {retrieved}"

    done = [d for e, d in events if e == "done"][0]
    answer = done["answer"]
    assert any(line.strip().startswith(("1.", "2.", "3.")) for line in answer.splitlines()), (
        f"answer must carry steps: {answer[:200]}"
    )
    cites = done.get("citations", [])
    assert len(cites) >= 1
    assert all(c["url"] in retrieved for c in cites), "citations must be in the retrieved set"

    # output cap: request-side max_tokens (if sent) and delivered length
    for call in mock_ai.chat_calls:
        if "max_tokens" in call["body"]:
            assert call["body"]["max_tokens"] <= 600
    long_answer = "token " * 2000  # 2000 cl100k tokens
    mock_ai.chat_script = [{"type": "ok", "answer": long_answer}]
    _, ev2 = ask(client, token, "how do I reset a password?")
    done2 = [d for e, d in ev2 if e == "done"][0]
    assert len(done2["answer"].split()) <= 600, "answer must be capped at <=600 output tokens"


def test_i3_citation_canonicalization_and_hallucination_strip(
    client, token, index_ready, mock_ai
) -> None:
    """Invariant I3: trailing-slash/fragment variant canonicalized into the retrieved
    set; hallucinated and external URLs stripped. [R5.S1]"""
    url = chunk0_url()
    variant = url.rstrip("/") + "/#section-2"
    fake = "https://help.taxdome.com/en/articles/definitely-not-in-corpus-xyz"
    evil = "https://evil.example.com/steal"
    mock_ai.chat_script = [
        {"type": "ok", "answer": f"1. Do this.\n2. Do that.\nSources: {variant} {fake} {evil}"}
    ]
    _, events = ask(client, token, "how do I reset a password?")
    done = [d for e, d in events if e == "done"][0]
    cited = [c["url"] for c in done.get("citations", [])]
    assert url in cited, f"variant must canonicalize to the retrieved URL: {cited}"
    assert fake not in cited and evil not in cited, f"hallucinated URLs must be stripped: {cited}"
    assert all(c in (url,) for c in cited), f"only retrieved-set members survive: {cited}"


def test_r5_s2_abstention_below_cosine_threshold(client, token, index_ready, mock_ai) -> None:
    """[R5.S2] top bge-m3 cosine below the calibrated threshold -> abstention SSE
    event and NO LLM call."""
    mock_ai.embed_mode = "orthogonal"
    _, events = ask(client, token, "what is the airspeed velocity of an unladen swallow?")
    names = event_names(events)
    assert "abstention" in names, f"expected abstention event, got {names}"
    assert mock_ai.chat_calls == [], "no LLM call may be made when the gate abstains"


def test_r5_s6_pre_token_failure_falls_back_once(client, token, index_ready, mock_ai) -> None:
    """[R5.S6] primary 5xx before first token -> retry once with CHAT_FALLBACK_MODEL."""
    mock_ai.chat_script = ["fail500", "ok"]
    _, events = ask(client, token, "how do I reset a password?")
    assert "done" in event_names(events)
    models = [c["model"] for c in mock_ai.chat_calls]
    assert models == [CHAT_MODEL, FALLBACK_MODEL], f"fallback order wrong: {models}"


def test_r5_s6_both_fail_error_no_partial_turn(client, token, index_ready, mock_ai, db) -> None:
    """[R5.S6] fallback also fails -> SSE error, Trace outcome=error, no completed Turn."""
    mock_ai.chat_script = ["fail500", "fail500"]
    _, events = ask(client, token, "how do I reset a password?")
    assert "error" in event_names(events), f"expected error event: {events}"
    con = db_connect(db)
    outcomes = [r["outcome"] for r in con.execute("SELECT outcome FROM traces").fetchall()]
    turns = con.execute("SELECT COUNT(*) c FROM turns WHERE answer != ''").fetchone()["c"]
    con.close()
    assert "error" in outcomes, f"Trace outcome must be error: {outcomes}"
    assert turns == 0, "no partial answer may be committed as a completed Turn"


def test_r5_s6_failure_after_stream_start_no_fallback(client, token, index_ready, mock_ai, db) -> None:
    """[R5.S6] primary fails AFTER streaming started -> error event, no partial Turn,
    no fallback retry (fallback is pre-first-token only)."""
    mock_ai.chat_script = [{"type": "drop_after_2"}]
    _, events = ask(client, token, "how do I reset a password?")
    assert "error" in event_names(events), f"expected error event: {events}"
    assert [c["model"] for c in mock_ai.chat_calls] == [CHAT_MODEL], "no fallback after stream start"
    con = db_connect(db)
    turns = con.execute("SELECT COUNT(*) c FROM turns WHERE answer != ''").fetchone()["c"]
    con.close()
    assert turns == 0, "partial stream must not be committed as a completed Turn"


def test_r5_s6_store_failure_after_done_best_effort(client, token, index_ready, db, capfd) -> None:
    """[R5.S6] D1 turn write fails after the stream completes -> answer delivered,
    stdout JSON trace authoritative, post-done error event, no completed Turn.

    Failure injection = REAL SQL triggers on the test DB (completed-answer writes
    abort), not an implementation hook.
    """
    con = db_connect(db)
    con.executescript(
        "CREATE TRIGGER fail_turn_insert BEFORE INSERT ON turns "
        "WHEN length(NEW.answer) > 0 BEGIN SELECT RAISE(ABORT, 'd1 write failed'); END;"
        "CREATE TRIGGER fail_turn_update BEFORE UPDATE ON turns "
        "WHEN length(NEW.answer) > 0 BEGIN SELECT RAISE(ABORT, 'd1 write failed'); END;"
    )
    con.commit()
    con.close()
    capfd.readouterr()
    _, events = ask(client, token, "how do I reset a password?")
    names = event_names(events)
    assert "token" in names and "done" in names, f"answer must still be delivered: {names}"
    assert "error" in names, f"expected post-done error event: {names}"
    assert names.index("done") < names.index("error"), "error must come after done"
    logs = capfd.readouterr().out
    trace_lines = []
    for line in logs.splitlines():
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict) and "trace_id" in obj:
            trace_lines.append(obj)
    assert trace_lines, "stdout JSON trace must be authoritative when the store fails"
    con = db_connect(db)
    turns = con.execute("SELECT COUNT(*) c FROM turns WHERE answer != ''").fetchone()["c"]
    con.close()
    assert turns == 0, "Turn must not be marked complete in the store"
