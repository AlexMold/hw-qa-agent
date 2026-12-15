"""R3 JWT auth (D014 zenith pattern) + invariant I1 (JWT on every product route).

Scenarios: [R3.S1] [R3.S2] [R3.S3]
Invariant I1: every product route requires a valid JWT; agentId scope comes only
from verified claims, never a client-supplied id.
"""

from __future__ import annotations

import os
import subprocess
import time

from harness import (
    REPO,
    TEST_JWT_SECRET,
    TEST_PASSWORD,
    VENV_PY,
    bearer,
    do_login,
    jwt_parts,
    jwt_sign,
    jwt_signature_ok,
)


def test_r3_s1_login_issues_token(client, login) -> None:
    """[R3.S1] login -> 200 {token, expires_at}; HS256, pinned iss/aud, exp-iat <= 24h, agentId."""
    res = client.post(
        "/api/auth/login", json={"password": TEST_PASSWORD, "agent_name": "ann"}
    )
    assert res.status_code == 200, f"expected 200, got {res.status_code}: {res.text[:200]}"
    body = res.json()
    assert "token" in body and "expires_at" in body
    header, payload, _ = jwt_parts(body["token"])
    assert header["alg"] == "HS256"
    assert payload.get("iss") and payload.get("aud"), "iss/aud must be pinned"
    assert isinstance(payload["exp"], (int, float)) and isinstance(payload["iat"], (int, float))
    assert payload["exp"] - payload["iat"] <= 24 * 3600
    assert payload["agentId"] == "ann"
    assert jwt_signature_ok(body["token"], TEST_JWT_SECRET), "signature must verify with JWT_SECRET"
    # pinned = stable across issuances
    t2 = do_login(client, "bob")
    _, p2, _ = jwt_parts(t2)
    assert (p2["iss"], p2["aud"]) == (payload["iss"], payload["aud"])


def test_r3_s2_wrong_or_missing_password_generic_401(client) -> None:
    """[R3.S2] wrong/missing password -> 401 {"error":"unauthorized"}, no cause detail."""
    for payload in (
        {"password": "wrong", "agent_name": "ann"},
        {"agent_name": "ann"},
    ):
        res = client.post("/api/auth/login", json=payload)
        assert res.status_code == 401, f"expected 401, got {res.status_code}"
        assert res.json() == {"error": "unauthorized"}


def test_r3_s2_bad_tokens_generic_401(client, login) -> None:
    """[R3.S2] expired/tampered/wrong-iss/wrong-aud/none/RS256 -> identical generic 401."""
    good = do_login(client, "ann")
    header, payload, _ = jwt_parts(good)
    now = int(time.time())
    expired = jwt_sign({**payload, "iat": now - 90000, "exp": now - 3600}, TEST_JWT_SECRET)
    tampered = jwt_sign({**payload, "agentId": "mallory"}, TEST_JWT_SECRET)
    wrong_iss = jwt_sign({**payload, "iss": "evil"}, TEST_JWT_SECRET)
    wrong_aud = jwt_sign({**payload, "aud": "evil"}, TEST_JWT_SECRET)
    alg_none = jwt_sign(payload, TEST_JWT_SECRET, header={"alg": "none", "typ": "JWT"})
    rs256 = jwt_sign(payload, TEST_JWT_SECRET, header={"alg": "RS256", "typ": "JWT"})
    for bad in (expired, tampered, wrong_iss, wrong_aud, alg_none, rs256, good + "x"):
        res = client.post(
            "/api/chat", json={"question": "how do I reset a password?"}, headers=bearer(bad)
        )
        assert res.status_code == 401, f"token variant accepted: {res.status_code}"
        assert res.json() == {"error": "unauthorized"}, "401 must not distinguish causes"


def test_r3_s2_login_rate_limited(client) -> None:
    """[R3.S2] more than 5 login attempts/min/IP -> 429."""
    codes = []
    for _ in range(7):
        res = client.post(
            "/api/auth/login", json={"password": "wrong", "agent_name": "ann"}
        )
        codes.append(res.status_code)
    assert 429 in codes[5:], f"6th+ attempt must be 429, got {codes}"


def test_r3_s3_weak_secret_fail_fast() -> None:
    """[R3.S3] JWT_SECRET missing or < 32 chars -> non-zero exit at startup."""
    for secret in (None, "short"):
        env = dict(os.environ)
        env.pop("JWT_SECRET", None)
        if secret is not None:
            env["JWT_SECRET"] = secret
        proc = subprocess.run(
            [str(VENV_PY), "-c", "import taxdome_qa.main"],
            cwd=REPO / "backend",
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert proc.returncode != 0, (
            f"app must fail fast with secret={secret!r}, but booted (exit 0)"
        )


def test_i1_product_routes_require_jwt(client) -> None:
    """Invariant I1: chat/sessions/feedback without a valid JWT -> 401 (not 501/422)."""
    checks = [
        ("post", "/api/chat", {"question": "how do I reset a password?"}),
        ("get", "/api/sessions/any-id", None),
        ("post", "/api/feedback", {"trace_id": "t", "thumbs_down": True}),
    ]
    for method, path, payload in checks:
        kwargs = {"json": payload} if payload is not None else {}
        res = getattr(client, method)(path, **kwargs)
        assert res.status_code == 401, f"{path} unauthenticated -> {res.status_code}, expected 401"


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
