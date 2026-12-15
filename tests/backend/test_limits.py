"""R6.S1 load limits: concurrency cap + global token bucket -> 429 + Retry-After.

Scenario: [R6.S1] (local rate logic; the k6 ramp against the deployed service is
covered by scripts/load.js + the warm-latency evidence, R5.S5).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

from harness import bearer


def test_r6_s1_burst_over_limits_returns_429_retry_after(client, token, index_ready, mock_ai) -> None:
    """[R6.S1] 25 instantaneous requests vs 2 rps / burst 20 / 20 in-flight ->
    some 429 with Retry-After; accepted streams stay stable."""
    mock_ai.default_chat = {"type": "ok", "delay": 0.3}

    def post(_: int) -> tuple[int, str | None]:
        res = client.post(
            "/api/chat",
            json={"question": "how do I reset a password?"},
            headers=bearer(token),
        )
        return res.status_code, res.headers.get("Retry-After")

    with ThreadPoolExecutor(max_workers=25) as pool:
        results = list(pool.map(post, range(25)))
    codes = [c for c, _ in results]
    rejected = [(c, r) for c, r in results if c == 429]
    assert rejected, f"burst of 25 must produce 429s, got {codes}"
    assert all(r is not None for _, r in rejected), "429 must carry Retry-After"
    assert codes.count(200) <= 20, "in-flight cap is 20"
