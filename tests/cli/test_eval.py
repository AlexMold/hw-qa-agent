"""Gold-set evaluation: composition, runner gate, model-fallback rerun.

Scenarios: [R9.S1] [R9.S2] [R9.S3]

RED-VALIDITY: eval/ does not exist yet; CLI calls run as subprocesses and assert
on exit codes / artifacts. A full 60-question judged run exceeds the 60 s suite
bound, so the runner's measured gate is locked as a committed run report
(docs/evidence/eval-report.json) plus a live entrypoint smoke - the same evidence
pattern tasks.md sanctions for CF-observed scenarios (reported in the stop report).
"""

from __future__ import annotations

import json
import subprocess

from harness import EVIDENCE, REPO, VENV_PY

GOLD = REPO / "eval" / "gold" / "questions.jsonl"
CALIBRATION = REPO / "eval" / "gold" / "calibration.jsonl"


def test_r9_s1_gold_set_composition() -> None:
    """[R9.S1] 60 GoldQuestions (50 in-corpus + 10 out), each with reference
    answer, expected citations, topic, in_corpus flag; a separate labelled
    calibration split (disjoint from the 60) tunes the abstention threshold."""
    assert GOLD.exists(), "gold set eval/gold/questions.jsonl missing"
    rows = [json.loads(line) for line in GOLD.read_text().splitlines() if line.strip()]
    assert len(rows) == 60, f"expected 60 gold questions, got {len(rows)}"
    in_corpus = [r for r in rows if r["in_corpus"]]
    out_corpus = [r for r in rows if not r["in_corpus"]]
    assert len(in_corpus) == 50 and len(out_corpus) == 10
    for r in rows:
        assert r.get("reference_answer"), "reference answer missing"
        assert isinstance(r.get("expected_citations"), list), "expected citations missing"
        assert r.get("topic"), "topic missing"
        assert isinstance(r.get("in_corpus"), bool), "in_corpus flag missing"
    assert CALIBRATION.exists(), "labelled calibration split missing"
    cal = [json.loads(line) for line in CALIBRATION.read_text().splitlines() if line.strip()]
    assert cal, "calibration split empty"
    assert all("label" in c for c in cal), "calibration rows must be labelled"
    gold_ids = {r.get("id", r["question"]) for r in rows}
    cal_ids = {c.get("id", c["question"]) for c in cal}
    assert not (gold_ids & cal_ids), "calibration split must be separate from the 60"


def test_r9_s2_runner_metrics_and_gate() -> None:
    """[R9.S2] `python -m eval.run` entrypoint exists; a recorded run with the
    fixed named judge reports the metrics and exits 0 iff the gates hold.

    Evidence contract (docs/evidence/eval-report.json):
    {judge: "@cf/zai-org/glm-5.3", rubric_pinned: true, exit_code: 0,
     acceptable_rate: >=0.85, citation_precision: >=0.90, citation_denominator: 50,
     abstention_correct: >=9, abstention_total: 10, advisory_coverage: 1.0,
     retrieval_p95_ms, ttft_p95_ms, total_p95_ms, cost_usd,
     human_spot_check: {questions: 10, ...}}  # reported, outside the exit code
    """
    proc = subprocess.run(
        [str(VENV_PY), "-m", "eval.run", "--help"],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=45,
    )
    assert proc.returncode == 0, (
        f"eval runner entrypoint missing: exit {proc.returncode}: "
        f"{(proc.stderr or proc.stdout)[-300:]}"
    )
    path = EVIDENCE / "eval-report.json"
    assert path.exists(), "eval run report missing (no recorded judged run)"
    ev = json.loads(path.read_text())
    assert ev["judge"] == "@cf/zai-org/glm-5.3", "judge must be the fixed named model"
    assert ev["rubric_pinned"] is True
    assert ev["acceptable_rate"] >= 0.85
    assert ev["citation_precision"] >= 0.90
    assert ev["citation_denominator"] == 50
    assert ev["abstention_correct"] >= 9 and ev["abstention_total"] == 10
    assert ev["advisory_coverage"] == 1.0
    for key in ("retrieval_p95_ms", "ttft_p95_ms", "total_p95_ms", "cost_usd"):
        assert key in ev, f"runner must report {key}"
    assert ev["exit_code"] == 0, "gates met -> runner must exit 0"
    assert ev["human_spot_check"]["questions"] == 10, "human spot check reported (outside exit code)"


def test_r9_s3_model_fallback_rerun() -> None:
    """[R9.S3] runner supports switching CHAT_MODEL to gpt-oss-120b via env and
    re-running (named reopen condition).

    Evidence contract (docs/evidence/eval-fallback.json):
    {chat_model: "@cf/openai/gpt-oss-120b", switched_via: "env", rerun: true,
     acceptable_rate: float, exit_code: int}
    """
    path = EVIDENCE / "eval-fallback.json"
    assert path.exists(), "fallback rerun evidence missing"
    ev = json.loads(path.read_text())
    assert ev["chat_model"] == "@cf/openai/gpt-oss-120b"
    assert ev["switched_via"] == "env", "switch must be env-driven (local restart / redeploy)"
    assert ev["rerun"] is True
    assert "acceptable_rate" in ev and "exit_code" in ev
