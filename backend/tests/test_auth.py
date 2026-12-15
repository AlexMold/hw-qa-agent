"""Unlocked unit tests for JWT auth (task 3). Locked oracle: tests/backend/test_auth.py."""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

from taxdome_qa.api.auth import AUD, ISS, issue_token, verify_token
from taxdome_qa.main import create_app

REPO = Path(__file__).resolve().parents[2]
SECRET = os.environ["JWT_SECRET"]
PASSWORD = os.environ["DEMO_PASSWORD"]


def _client() -> TestClient:
    return TestClient(create_app())


def test_login_issues_valid_jwt() -> None:
    client = _client()
    res = client.post("/api/auth/login", json={"password": PASSWORD, "agent_name": "ann"})
    assert res.status_code == 200
    body = res.json()
    claims = verify_token(body["token"], SECRET)
    assert claims["agentId"] == "ann"
    assert claims["iss"] == ISS and claims["aud"] == AUD
    assert claims["exp"] - claims["iat"] <= 24 * 3600
    assert "expires_at" in body


def test_missing_password_generic_401() -> None:
    client = _client()
    res = client.post("/api/auth/login", json={"agent_name": "ann"})
    assert res.status_code == 401
    assert res.json() == {"error": "unauthorized"}


def test_login_rate_limited_after_five() -> None:
    client = _client()
    codes = [
        client.post("/api/auth/login", json={"password": "wrong", "agent_name": "ann"}).status_code
        for _ in range(7)
    ]
    assert 429 in codes[5:]


def test_verify_rejects_alg_none() -> None:
    import jwt as pyjwt

    payload = {"iss": ISS, "aud": AUD, "agentId": "ann", "exp": int(time.time()) + 60}
    token = pyjwt.encode(payload, SECRET, algorithm="HS256")
    header, payload_seg, _sig = token.split(".")
    none_token = f"{header}.{payload_seg}."
    try:
        verify_token(none_token, SECRET)
        raise AssertionError("alg-none token accepted")
    except Exception:
        pass


def test_weak_secret_fail_fast() -> None:
    env = dict(os.environ)
    env["JWT_SECRET"] = "short"
    proc = subprocess.run(
        [sys.executable, "-c", "import taxdome_qa.main"],
        cwd=REPO / "backend",
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode != 0


def test_minter_refuses_production() -> None:
    env = dict(os.environ)
    env["APP_ENV"] = "production"
    proc = subprocess.run(
        [sys.executable, "-m", "taxdome_qa.api.minter", "--agent-name", "ann"],
        cwd=REPO / "backend",
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode != 0
    assert "production" in proc.stderr


def test_minter_dev_issues_token() -> None:
    env = dict(os.environ)
    env.pop("APP_ENV", None)
    env.pop("ENV", None)
    proc = subprocess.run(
        [sys.executable, "-m", "taxdome_qa.api.minter", "--agent-name", "ann"],
        cwd=REPO / "backend",
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0
    claims = verify_token(proc.stdout.strip(), SECRET)
    assert claims["agentId"] == "ann"


def test_issue_token_pinned_iss_aud_stable() -> None:
    t1, _ = issue_token("ann", SECRET)
    t2, _ = issue_token("bob", SECRET)
    c1, c2 = verify_token(t1, SECRET), verify_token(t2, SECRET)
    assert (c1["iss"], c1["aud"]) == (c2["iss"], c2["aud"])
