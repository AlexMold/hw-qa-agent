"""Fixed named judge (R9.S2, D019): @cf/zai-org/glm-5.3 with a pinned rubric.

The rubric text below is the pinned version 1 - changing it requires a new
version tag and a re-run, never a silent edit. The judge scores acceptability
of an answer against the gold reference; it does NOT score citations (those are
checked deterministically against expected_citations in eval/metrics.py).
"""

from __future__ import annotations

import json
import re
import time
from typing import Any

from taxdome_qa.llm.workers_ai import WorkersAI, WorkersAIError

JUDGE_MODEL = "@cf/zai-org/glm-5.3"
RUBRIC_VERSION = "1"
RUBRIC = (
    "You are a strict evaluator of a help-desk RAG assistant for TaxDome support agents. "
    "You receive QUESTION, REFERENCE_ANSWER (ground truth written from the official "
    "TaxDome documentation) and CANDIDATE_ANSWER (the assistant's reply). "
    "Judge acceptability with this pinned rubric:\n"
    "acceptable=true ONLY IF ALL of:\n"
    "1. The candidate is factually consistent with the reference: no contradicted or "
    "fabricated steps, settings paths, numbers or conditions.\n"
    "2. The candidate covers the core procedure or fact the reference states. Minor "
    "omissions of non-essential detail are acceptable; missing the core action is not.\n"
    "3. The candidate is a usable answer to the question: not a refusal, not 'I don't "
    "know', not off-topic.\n"
    "Extra correct detail and different wording are fine. Judge meaning, not style. "
    "If the candidate refuses or says it does not know while the reference contains an "
    "answer, acceptable=false.\n"
    'Reply with ONLY a JSON object, no other text: {"acceptable": true|false, '
    '"reason": "<one sentence>"}.'
)

_JSON = re.compile(r"\{.*\}", re.DOTALL)


class JudgeError(RuntimeError):
    """The judge could not produce a verdict (upstream failure or unparseable reply)."""


def parse_verdict(text: str) -> dict[str, Any]:
    """Extract the JSON verdict from the judge reply (tolerates reasoning wrappers)."""
    m = _JSON.search(text)
    if not m:
        raise JudgeError(f"no JSON object in judge reply: {text[:200]}")
    obj = json.loads(m.group(0))
    if not isinstance(obj.get("acceptable"), bool):
        raise JudgeError(f"judge verdict missing boolean acceptable: {obj}")
    return {"acceptable": obj["acceptable"], "reason": str(obj.get("reason", ""))[:500]}


def judge_answer(
    ai: WorkersAI, question: str, reference: str, candidate: str, attempts: int = 4
) -> dict[str, Any]:
    """Score one answer. Returns {acceptable, reason, usage:{prompt_tokens,completion_tokens}}.

    429 (judge rpm limit) backs off and retries; other failures retry once.
    Raises JudgeError after `attempts` failures - the runner records the failure
    honestly (acceptable=false + judge_error), never a fabricated verdict.
    """
    payload = json.dumps(
        {"QUESTION": question, "REFERENCE_ANSWER": reference, "CANDIDATE_ANSWER": candidate}
    )
    messages = [
        {"role": "system", "content": RUBRIC},
        {"role": "user", "content": payload},
    ]
    last: Exception | None = None
    for _ in range(attempts):
        try:
            result = ai.complete(messages, JUDGE_MODEL, max_tokens=8192)
            choices = result.get("choices") or []
            content = (choices[0].get("message") or {}).get("content") if choices else None
            if not content:
                content = result.get("response")  # legacy wire format
            if not content:
                raise JudgeError(f"empty judge reply: {str(result)[:200]}")
            verdict = parse_verdict(str(content))
            usage = result.get("usage") or {}
            verdict["usage"] = {
                "prompt_tokens": int(usage.get("prompt_tokens", 0)),
                "completion_tokens": int(usage.get("completion_tokens", 0)),
            }
            return verdict
        except (WorkersAIError, JudgeError, ValueError, KeyError) as exc:
            last = exc
            # 429 = judge rate limit: back off before retrying (paid tier ~20 rpm).
            time.sleep(6 if getattr(exc, "status", None) == 429 else 2)
    raise JudgeError(f"judge failed after {attempts} attempts: {last}")