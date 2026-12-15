"""Dev JWT minter CLI. Refuses to run in production (APP_ENV/ENV=production).

    JWT_SECRET=<dev-secret> python -m taxdome_qa.api.minter --agent-name ann

Stateless auth (D014): a minted token with the correct secret/iss/aud is accepted
by the API exactly like a login-issued one.
"""

from __future__ import annotations

import argparse
import os
import sys

from taxdome_qa.api.auth import issue_token, validate_auth_config


def is_production() -> bool:
    env = (os.environ.get("APP_ENV") or os.environ.get("ENV") or "dev").lower()
    return env in ("production", "prod")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="minter")
    parser.add_argument("--agent-name", required=True)
    args = parser.parse_args(argv)
    if is_production():
        print("dev-minter refuses to run in production", file=sys.stderr)
        return 1
    secret = validate_auth_config()
    token, expires_at = issue_token(args.agent_name, secret)
    print(token)
    print(f"expires_at={expires_at.isoformat()}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
