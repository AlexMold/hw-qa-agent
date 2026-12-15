"""JWT auth (D014 zenith pattern): HS256 login, pinned iss/aud, generic 401, fail-fast.

agentId comes only from verified claims. The dev-minter (minter.py) refuses production.
"""

from __future__ import annotations

import hmac
import os
import time
from datetime import UTC, datetime
from typing import Any

import jwt
from fastapi import Header, Request

ISS = "taxdome-help-qa"
AUD = "taxdome-help-qa-support"
TTL_SECONDS = 24 * 3600
MIN_SECRET_LEN = 32
LOGIN_LIMIT = 5
LOGIN_WINDOW = 60.0


class Unauthorized(Exception):
    """Raised for any auth failure; the handler returns a generic 401 (no cause detail)."""


class RateLimited(Exception):
    """Raised when login attempts exceed the per-IP window."""


def validate_auth_config() -> str:
    """Fail fast at startup if JWT_SECRET is missing or shorter than 32 chars (R3.S3)."""
    secret = os.environ.get("JWT_SECRET", "")
    if len(secret) < MIN_SECRET_LEN:
        raise RuntimeError(
            f"JWT_SECRET must be set and at least {MIN_SECRET_LEN} characters (got {len(secret)})"
        )
    return secret


def issue_token(agent_name: str, secret: str) -> tuple[str, datetime]:
    now = int(time.time())
    payload = {
        "iss": ISS,
        "aud": AUD,
        "iat": now,
        "exp": now + TTL_SECONDS,
        "agentId": agent_name,
    }
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token, datetime.fromtimestamp(now + TTL_SECONDS, tz=UTC)


def verify_token(token: str, secret: str) -> dict[str, Any]:
    """Verify HS256 + pinned iss/aud + exp/iat. Any failure raises (caller maps to 401)."""
    return jwt.decode(
        token,
        secret,
        algorithms=["HS256"],
        issuer=ISS,
        audience=AUD,
        options={"require": ["exp", "iat"]},
    )


def require_agent(
    request: Request, authorization: str | None = Header(default=None)
) -> str:
    """FastAPI dependency: every product route requires a valid JWT; returns agentId.

    Stateless per D014: HS256 + pinned iss/aud + exp/iat is the whole check.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise Unauthorized()
    token = authorization[len("Bearer ") :].strip()
    try:
        claims = verify_token(token, validate_auth_config())
    except Exception as exc:  # noqa: BLE001 - all auth failures map to one generic 401
        raise Unauthorized() from exc
    agent_id = claims.get("agentId")
    if not agent_id:
        raise Unauthorized()
    return str(agent_id)


def check_login_rate(state: object, ip: str) -> None:
    """Sliding-window login rate limit: >5 attempts/min/IP -> 429. State lives on the app."""
    attempts: dict[str, list[float]] = getattr(state, "login_attempts", {})
    now = time.monotonic()
    window = [t for t in attempts.get(ip, []) if now - t < LOGIN_WINDOW]
    if len(window) >= LOGIN_LIMIT:
        attempts[ip] = window
        raise RateLimited()
    window.append(now)
    attempts[ip] = window


def password_ok(presented: str | None) -> bool:
    expected = os.environ.get("DEMO_PASSWORD", "")
    if not presented or not expected:
        return False
    return hmac.compare_digest(presented, expected)
