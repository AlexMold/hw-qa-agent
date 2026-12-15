"""Unlocked unit tests for the eval package (task 10): metric math + judge parsing.

The locked behavioral suite (tests/cli/test_eval.py) checks composition + the
committed live-run evidence; these check the deterministic metric/judge logic.
"""

from __future__ import annotations

import pytest

from eval.judge import JudgeError, parse_verdict
from eval.metrics import compute_metrics, p95, question_citation_precision, token_cost


def test_p95_nearest_rank() -> None:
    assert p95([]) == 0.0
    assert p95([10.0]) == 10.0
    assert p95([float(i) for i in range(1, 101)]) == 95.0


def test_citation_precision_canonicalized() -> None:
    url = "https://help.taxdome.com/article/100-adding-accounts"
    assert question_citation_precision([url + "/#x"], [url]) == 1.0
    assert question_citation_precision([url, "https://evil.example.com"], [url]) == 0.5
    assert question_citation_precision([], [url]) == 0.0


def test_token_cost_pricing() -> None:
    assert token_cost("@cf/zai-org/glm-5.3", 1_000_000, 0) == pytest.approx(1.40)
    assert token_cost("@cf/zai-org/glm-5.3", 0, 1_000_000) == pytest.approx(4.40)
    assert token_cost("@cf/google/gemma-4-26b-a4b-it", 5000, 500) == 0.0
    assert token_cost("@cf/openai/gpt-oss-120b", 1_000_000, 1_000_000) == pytest.approx(1.10)


def _row(i: int, **kw: object) -> dict:
    base = {
        "id": f"g{i:03d}", "in_corpus": True, "topic": "how-to",
        "expected_citations": ["https://help.taxdome.com/article/x"],
        "citations": ["https://help.taxdome.com/article/x"],
        "abstained": False, "acceptable": True, "advisory_present": False,
        "error": None, "retrieval_ms": 10.0, "ttft_ms": 100.0, "total_ms": 500.0,
        "cost_usd": 0.001,
    }
    base.update(kw)
    return base


def test_gates_pass_and_fail() -> None:
    rows = [_row(i) for i in range(1, 51)]
    rows += [_row(i, in_corpus=False, topic="out", abstained=True, acceptable=False,
                  citations=[], expected_citations=[]) for i in range(51, 61)]
    m = compute_metrics(rows)
    assert m["exit_code"] == 0
    assert m["acceptable_rate"] == 1.0
    assert m["citation_precision"] == 1.0
    assert m["abstention_correct"] == 10
    # 8 unacceptable answers -> 42/50 = 0.84 < 0.85 -> exit 1
    for r in rows[:8]:
        r["acceptable"] = False
    assert compute_metrics(rows)["exit_code"] == 1


def test_advisory_coverage_sensitive_only() -> None:
    rows = [_row(i) for i in range(1, 51)]
    rows[0]["topic"] = "payments"
    rows[0]["advisory_present"] = False  # answered sensitive without advisory
    rows += [_row(i, in_corpus=False, topic="out", abstained=True, citations=[],
                  expected_citations=[]) for i in range(51, 61)]
    m = compute_metrics(rows)
    assert m["advisory_coverage"] == 0.0
    assert m["gates"]["advisory"] is False
    rows[0]["advisory_present"] = True
    assert compute_metrics(rows)["advisory_coverage"] == 1.0


def test_parse_verdict_tolerates_wrappers() -> None:
    v = parse_verdict('Sure. {"acceptable": true, "reason": "covers the steps"} hope it helps')
    assert v["acceptable"] is True
    with pytest.raises(JudgeError):
        parse_verdict("no json here")
    with pytest.raises(JudgeError):
        parse_verdict('{"acceptable": "yes"}')