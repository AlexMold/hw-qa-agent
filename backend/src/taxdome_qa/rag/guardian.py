"""Guardian (task 7, R5.S3, invariants I3/I4): citation validation + topic guard.

Citation validation: a canonicalized URL must be a member of the retrieved chunk
URL set; hallucinated/external URLs are stripped from the citation list.
Topic guard: payments/permissions/tax markers in the question or the cited
article titles/URLs require >=1 valid Citation plus the Advisory line, else the
Answer becomes an Abstention (cite-or-abstain).

A7 named limits (docs/known-limits.md): canonicalization covers fragment /
trailing-slash / scheme+host case only - exotic variants may slip; the topic
guard is keyword/category markers - novel phrasings may miss.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

from taxdome_qa.ports import Chunk

ADVISORY = "not certain - verify in the article"

_URL = re.compile(r"https?://[^\s<>\"')\]]+", re.IGNORECASE)

# Keyword/category markers for payments/permissions/tax. Deliberately narrow:
# question text + article title/URL path, never full chunk text (the whole
# corpus is a tax product; full-text markers would flag every answer).
_TOPIC_PATTERNS = {
    "payments": re.compile(
        r"\b(?:payments?|billing|invoices?|cards?|refunds?|charges?|subscriptions?"
        r"|stripe|payouts?|chargebacks?|disput\w*|prepayments?|deposits?"
        r"|ach|sepa|google pay|apple pay|amex|american express)\b",
        re.IGNORECASE,
    ),
    "permissions": re.compile(
        r"\b(?:permissions?|roles?|access rights|admin rights|team members?"
        r"|teammates?|employees?|firm owner|ownership)\b",
        re.IGNORECASE,
    ),
    "tax": re.compile(
        r"\b(?:tax(?:es|ation)?|1099|w-?9|vat|irs|transcripts?|7216|caf)\b",
        re.IGNORECASE,
    ),
}
_SENSITIVE = re.compile(
    "|".join(p.pattern for p in _TOPIC_PATTERNS.values()), re.IGNORECASE
)


def canonical_url(url: str) -> str:
    """Strip fragment + trailing slash, lowercase scheme+host, preserve path (I3)."""
    parts = urlsplit(url.strip())
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), parts.query, "")
    )


def extract_citations(answer: str, chunks: list[Chunk]) -> list[dict[str, str]]:
    """URLs in the answer, canonicalized into the retrieved set; everything else stripped."""
    by_canon = {canonical_url(c.article_url): c for c in chunks}
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for m in _URL.finditer(answer):
        raw = m.group(0).rstrip(".,;:!?")
        chunk = by_canon.get(canonical_url(raw))
        if chunk is not None and chunk.article_url not in seen:
            seen.add(chunk.article_url)
            out.append({"url": chunk.article_url, "title": chunk.title})
    return out


def is_sensitive(question: str, chunks: list[Chunk]) -> bool:
    """Payments/permissions/tax markers in the question or cited article metadata."""
    if _SENSITIVE.search(question):
        return True
    return any(
        _SENSITIVE.search(c.title) or _SENSITIVE.search(urlsplit(c.article_url).path)
        for c in chunks
    )


def topic_of(question: str, chunks: list[Chunk]) -> str:
    """Analytics topic label (query_events.topics): first matching sensitive
    category in the question or article metadata, else 'general'."""
    haystacks = [question, *(c.title for c in chunks),
                 *(urlsplit(c.article_url).path for c in chunks)]
    for topic, pattern in _TOPIC_PATTERNS.items():
        if any(pattern.search(h) for h in haystacks):
            return topic
    return "general"


@dataclass(frozen=True)
class GuardVerdict:
    abstain: bool
    citations: list[dict[str, str]]
    advisory: str | None = None
    reason: str | None = None


def guard(answer: str, question: str, chunks: list[Chunk]) -> GuardVerdict:
    """Cite-or-abstain on sensitive topics (I4); validated citations always (I3)."""
    citations = extract_citations(answer, chunks)
    if is_sensitive(question, chunks):
        if not citations:
            return GuardVerdict(abstain=True, citations=[], reason="sensitive_no_citation")
        return GuardVerdict(abstain=False, citations=citations, advisory=ADVISORY)
    return GuardVerdict(abstain=False, citations=citations)
