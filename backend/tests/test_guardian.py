"""Task 7 differential (A7): URL-variant set + human-labelled sensitive questions.

Ground truth = the human-labelled tables below, NOT the guard's own output.
Limit classes under test: (a) canonicalization = fragment/trailing-slash/
scheme-host-case rules (exotic variants may slip - labelled as such);
(b) topic guard = keyword/category markers (novel phrasings may miss).
"""

from __future__ import annotations

import pytest

from taxdome_qa.ports import Chunk
from taxdome_qa.rag.guardian import (
    ADVISORY,
    canonical_url,
    extract_citations,
    guard,
    is_sensitive,
)

BASE = "https://help.taxdome.com/article/100-adding-accounts"

# (raw URL, expected canonical form) - human-labelled variant set.
URL_VARIANTS = [
    (BASE, BASE),
    (BASE + "/", BASE),
    (BASE + "#section-2", BASE),
    (BASE + "/#section-2", BASE),
    (BASE + "//", BASE),
    ("HTTPS://Help.TaxDome.com/article/100-adding-accounts", BASE),
    ("https://HELP.TAXDOME.COM/article/100-adding-accounts/", BASE),
    ("  " + BASE + "  ", BASE),
    (BASE + "?x=1", BASE + "?x=1"),  # query preserved
    (BASE + "?x=1#frag", BASE + "?x=1"),
    # Path case is PRESERVED (only scheme+host lowercased):
    (
        "https://help.taxdome.com/article/100-Adding-Accounts",
        "https://help.taxdome.com/article/100-Adding-Accounts",
    ),
    # Exotic variants the rules do NOT normalize (A7 named limit, labelled):
    ("http://help.taxdome.com/article/100-adding-accounts", "http://help.taxdome.com/article/100-adding-accounts"),
    ("https://www.taxdome.com/article/100-adding-accounts", "https://www.taxdome.com/article/100-adding-accounts"),
]


@pytest.mark.parametrize(("raw", "expected"), URL_VARIANTS)
def test_canonical_url_variant_set(raw: str, expected: str) -> None:
    assert canonical_url(raw) == expected


RETRIEVED = [Chunk(chunk_id="c0", article_url=BASE, title="Add client accounts", text="t")]

# (URL in the answer, expected citation membership) - human-labelled.
MEMBERSHIP = [
    (BASE, True),
    (BASE + "/#section-2", True),
    ("HTTPS://Help.TaxDome.com/article/100-adding-accounts/", True),
    (BASE + "?x=1", False),  # query differs -> not the same canonical member
    ("https://help.taxdome.com/article/100-adding-accounts-extra", False),
    ("https://help.taxdome.com/en/articles/fake-xyz", False),
    ("https://evil.example.com/steal", False),
    ("http://help.taxdome.com/article/100-adding-accounts", False),  # scheme variant slips
]


@pytest.mark.parametrize(("url", "expected"), MEMBERSHIP)
def test_citation_membership_differential(url: str, expected: bool) -> None:
    cites = extract_citations(f"1. Step.\nSource: {url}", RETRIEVED)
    assert ([c["url"] for c in cites] == [BASE]) is expected


# (question, expected sensitive) - human-labelled ground truth.
SENSITIVE_LABELS = [
    ("how do I update my payment settings?", True),
    ("how do I change tax settings for my account?", True),
    ("where do I add a credit card?", True),
    ("can I get a refund for my subscription?", True),
    ("how do I set permissions for a client?", True),
    ("what roles can I assign to team members?", True),
    ("where is the 1099 form?", True),
    ("how do I reset a password?", False),
    ("what about two-factor authentication?", False),
    ("and how do I export data?", False),
    ("what is the airspeed velocity of an unladen swallow?", False),
    ("how do I add a client account?", False),
    # Novel phrasing without a marker word: the keyword guard misses it (A7).
    ("where do I change what my staff can see?", False),
]


@pytest.mark.parametrize(("question", "expected"), SENSITIVE_LABELS)
def test_sensitive_topic_labels(question: str, expected: bool) -> None:
    assert is_sensitive(question, []) is expected


def test_article_title_marker_flags_sensitive() -> None:
    chunks = [
        Chunk(chunk_id="c1", article_url=BASE, title="Actions with recurring invoices", text="t")
    ]
    assert is_sensitive("how do I reset a password?", chunks) is True


def test_guard_sensitive_with_citation_adds_advisory() -> None:
    verdict = guard(f"1. Step.\nSource: {BASE}", "how do I update my payment settings?", RETRIEVED)
    assert not verdict.abstain
    assert verdict.advisory == ADVISORY
    assert verdict.citations == [{"url": BASE, "title": "Add client accounts"}]


def test_guard_sensitive_without_valid_citation_abstains() -> None:
    fake = "https://help.taxdome.com/en/articles/fake-xyz"
    verdict = guard(f"1. Step.\nSource: {fake}", "how do I change tax settings?", RETRIEVED)
    assert verdict.abstain
    assert verdict.reason == "sensitive_no_citation"
    assert verdict.citations == []


def test_guard_benign_strips_hallucination_without_advisory() -> None:
    fake = "https://help.taxdome.com/en/articles/fake-xyz"
    verdict = guard(f"1. Step.\nSource: {fake}", "how do I export data?", RETRIEVED)
    assert not verdict.abstain
    assert verdict.advisory is None
    assert verdict.citations == []
