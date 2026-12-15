"""Eval metrics + gates (R9.S2) and cost accounting (D015/D019/D024).

Metric definitions (pinned):
- acceptable_rate = judge-acceptable answers / 50 in-corpus questions. An
  in-corpus question that abstained or errored counts as NOT acceptable.
- citation_precision = MACRO average over the 50 in-corpus questions of
  per-question precision = |cited ∩ expected| / |cited| (canonicalized URLs);
  a question with no emitted citations scores 0. Denominator is fixed at 50.
- abstention_correct = out-of-corpus questions where the service abstained.
- advisory_coverage = answered sensitive (payments/permissions/tax) in-corpus
  questions carrying the Advisory line / answered sensitive questions.
  Abstained sensitive questions are excluded (I4 allows cite-or-abstain).
- p95 = nearest-rank percentile over the per-question measurements.

Cost: judge tokens are the REAL API usage; chat/embedding tokens are cl100k
approximations (the model tokenizers are not exposed on the streaming wire) -
a named assumption, recorded in the report notes.
"""

from __future__ import annotations

import math
from typing import Any

from taxdome_qa.rag.guardian import canonical_url

ACCEPTABLE_MIN = 0.85
PRECISION_MIN = 0.90
ABSTENTION_MIN = 9
ADVISORY_MIN = 1.0
IN_CORPUS_TOTAL = 50
OUT_TOTAL = 10
SENSITIVE_TOPICS = frozenset({"payments", "permissions", "tax"})

# USD per 1M tokens (input, output). Sources: D015 (bge-m3 $0.012/M; free-plan
# chat $0 within allocation), D019 (glm-5.3 judge $1.40/$4.40), Cloudflare
# published list price for gpt-oss-120b ($0.35/$0.75, web-verified 2026-12-15).
PRICE_PER_M: dict[str, tuple[float, float]] = {
    "@cf/baai/bge-m3": (0.012, 0.0),
    "@cf/zai-org/glm-5.3": (1.40, 4.40),
    "@cf/openai/gpt-oss-120b": (0.35, 0.75),
    "@cf/google/gemma-4-26b-a4b-it": (0.0, 0.0),
    "@cf/zai-org/glm-4.7-flash": (0.0, 0.0),
}


def token_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    pin, pout = PRICE_PER_M.get(model, (0.0, 0.0))
    return (input_tokens * pin + output_tokens * pout) / 1_000_000


def p95(values: list[float]) -> float:
    """Nearest-rank 95th percentile; 0.0 for an empty sample."""
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return round(ordered[idx], 1)


def question_citation_precision(cited: list[str], expected: list[str]) -> float:
    if not cited:
        return 0.0
    want = {canonical_url(u) for u in expected}
    got = {canonical_url(u) for u in cited}
    return len(got & want) / len(got)


def compute_metrics(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate per-question results into the R9.S2 metric set + gate verdicts."""
    in_rows = [r for r in results if r["in_corpus"]]
    out_rows = [r for r in results if not r["in_corpus"]]
    acceptable = sum(1 for r in in_rows if r.get("acceptable"))
    precision_sum = sum(
        question_citation_precision(r.get("citations") or [], r.get("expected_citations") or [])
        for r in in_rows
    )
    abstention_correct = sum(1 for r in out_rows if r.get("abstained"))
    sensitive_answered = [
        r for r in in_rows if r["topic"] in SENSITIVE_TOPICS and not r.get("abstained")
    ]
    advisory_ok = sum(1 for r in sensitive_answered if r.get("advisory_present"))
    advisory_coverage = (
        advisory_ok / len(sensitive_answered) if sensitive_answered else 1.0
    )
    answered = [r for r in results if not r.get("abstained") and not r.get("error")]
    metrics: dict[str, Any] = {
        "acceptable_rate": round(acceptable / IN_CORPUS_TOTAL, 4),
        "acceptable_count": acceptable,
        "citation_precision": round(precision_sum / IN_CORPUS_TOTAL, 4),
        "citation_denominator": IN_CORPUS_TOTAL,
        "abstention_correct": abstention_correct,
        "abstention_total": OUT_TOTAL,
        "advisory_coverage": round(advisory_coverage, 4),
        "advisory_denominator": len(sensitive_answered),
        "retrieval_p95_ms": p95([r["retrieval_ms"] for r in results if r.get("retrieval_ms")]),
        "ttft_p95_ms": p95([r["ttft_ms"] for r in answered if r.get("ttft_ms") is not None]),
        "total_p95_ms": p95([r["total_ms"] for r in results if r.get("total_ms") is not None]),
        "cost_usd": round(sum(r.get("cost_usd", 0.0) for r in results), 6),
    }
    metrics["gates"] = {
        "acceptable": metrics["acceptable_rate"] >= ACCEPTABLE_MIN,
        "citation_precision": metrics["citation_precision"] >= PRECISION_MIN,
        "abstention": metrics["abstention_correct"] >= ABSTENTION_MIN,
        "advisory": metrics["advisory_coverage"] >= ADVISORY_MIN,
    }
    metrics["exit_code"] = 0 if all(metrics["gates"].values()) else 1
    return metrics