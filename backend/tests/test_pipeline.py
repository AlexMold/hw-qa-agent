"""Task 6 unit: history window (cl100k budget), URL canonicalization, citation strip."""

from taxdome_qa.ports import Chunk
from taxdome_qa.rag.pipeline import build_history, canonical_url, extract_citations


def _turns(n: int, long_answers: bool = False) -> list[dict[str, object]]:
    answer = ("word " * 500).strip() if long_answers else "short answer"
    return [
        {"question_sanitized": f"question {i}", "answer": answer} for i in range(n)
    ]


def test_history_keeps_last_6_short_turns() -> None:
    msgs = build_history(_turns(8))
    users = [m for m in msgs if m["role"] == "user"]
    assert len(users) == 6
    assert users[-1]["content"] == "question 7"


def test_history_truncates_long_turns_to_1500_tokens() -> None:
    msgs = build_history(_turns(6, long_answers=True))
    users = [m for m in msgs if m["role"] == "user"]
    assert len(users) < 6, "6 x ~500-token answers exceed the 1500 budget"
    assert users[-1]["content"] == "question 5", "most recent turn survives"


def test_canonical_url_rules() -> None:
    base = "https://help.taxdome.com/article/100-adding-accounts"
    assert canonical_url(base + "/#section-2") == base
    assert canonical_url("HTTPS://Help.TaxDome.com/article/100-adding-accounts/") == base
    assert canonical_url(base + "?x=1") == base + "?x=1"  # query preserved


def test_citations_strip_hallucinated_and_external() -> None:
    url = "https://help.taxdome.com/article/100-adding-accounts"
    chunks = [Chunk(chunk_id="c0", article_url=url, title="Add client accounts", text="t")]
    answer = (
        f"1. Do this.\n2. Do that.\nSources: {url}/#section-2 "
        "https://help.taxdome.com/en/articles/definitely-not-in-corpus-xyz "
        "https://evil.example.com/steal"
    )
    cites = extract_citations(answer, chunks)
    assert cites == [{"url": url, "title": "Add client accounts"}]
