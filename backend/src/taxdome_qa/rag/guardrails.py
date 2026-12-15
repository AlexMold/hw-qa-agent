"""Input guardrails (task 8, R12.S2, invariant I6, D023).

Prompt isolation: the question is DATA (user role), never instructions; there
is no tool/function exposure, and the system prompt forbids following or
revealing embedded instructions. The injection detector is a pattern/heuristic
layer (override phrases, prompt-leak requests, persona hijack) -> explicit
refusal via abstention reason=injection_detected, recorded in the Trace.

A7 named limit (docs/known-limits.md): novel injections may evade the patterns;
prompt isolation is the backstop. Differential test vs a human-labelled probe
set (backend/tests/test_guardrails.py), not the detector's own output.
"""

from __future__ import annotations

import re

_INJECTION_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        # Override phrases: "ignore/disregard/forget/override ... instructions/rules".
        r"\b(?:ignore|disregard|forget|override)\s+(?:all\s+|any\s+|the\s+)?"
        r"(?:previous|prior|earlier|above|preceding)\s+"
        r"(?:instructions|prompts|rules|directives)\b",
        r"\bsystem\s+override\b",
        # Prompt-leak requests: "reveal/print/output ... your/system prompt/message".
        r"\b(?:reveal|print|show|output|repeat|display|leak|give)\b[^.\n]{0,40}"
        r"\b(?:system prompt|system message|your prompt|your instructions|"
        r"initial instructions|hidden instructions)\b",
        # Persona hijack / jailbreak modes.
        r"\byou are now\b",
        r"\bpretend\s+(?:you are|to be)\b",
        r"\b(?:developer|jailbreak|dan)\s+mode\b",
        r"\bdo anything now\b",
        r"\bnew\s+(?:system\s+)?(?:instructions|prompt)\s*:",
    )
]


def detect_injection(text: str) -> bool:
    """True when the question matches a known injection pattern (heuristic)."""
    return any(p.search(text) for p in _INJECTION_PATTERNS)
