"""Backend test env: a dev JWT_SECRET (>=32) + DEMO_PASSWORD before any app import.

Production secrets come from the environment; these are dev-only test values.
"""

import os

os.environ.setdefault("JWT_SECRET", "dev-backend-test-secret-0123456789abcdef")
os.environ.setdefault("DEMO_PASSWORD", "dev-test-password")
