"""Task 9 unit: global token bucket (R6.S1 local rate logic), deterministic clock.

The deployed k6 ramp (scripts/load.js) and CF-observed cold start/latency
(R6.S2/R5.S5) lock at Checkpoint 13-14; the in-flight semaphore + 429 +
Retry-After integration is covered by the locked tests/backend/test_limits.py.
"""

from __future__ import annotations

from taxdome_qa.api.limits import BURST, RATE, TokenBucket


class FakeClock:
    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        return self.t

    def advance(self, dt: float) -> None:
        self.t += dt


def test_burst_20_then_reject_with_retry_after() -> None:
    clock = FakeClock()
    bucket = TokenBucket(clock=clock)
    assert all(bucket.try_acquire() for _ in range(BURST))
    assert not bucket.try_acquire()
    assert bucket.retry_after() >= 1


def test_refill_at_2_rps() -> None:
    clock = FakeClock()
    bucket = TokenBucket(clock=clock)
    for _ in range(BURST):
        bucket.try_acquire()
    clock.advance(0.5)  # +1 token at 2 rps
    assert bucket.try_acquire()
    assert not bucket.try_acquire()
    clock.advance(1.0)  # +2 tokens
    assert bucket.try_acquire()
    assert bucket.try_acquire()
    assert not bucket.try_acquire()
    assert RATE == 2.0


def test_burst_capped_after_long_idle() -> None:
    clock = FakeClock()
    bucket = TokenBucket(clock=clock)
    for _ in range(BURST):
        bucket.try_acquire()
    clock.advance(3600)  # tokens cap at burst, never accumulate beyond it
    assert all(bucket.try_acquire() for _ in range(BURST))
    assert not bucket.try_acquire()
