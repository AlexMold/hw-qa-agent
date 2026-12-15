"""Task 6 unit: hybrid RRF ranking on a self-contained mini index (no corpus needed).

Covers what the locked HTTP suite does not pin directly: the <=2-per-article cap
and top_cosine as absolute (whole-index) relevance.
"""

import json
import sqlite3
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pytest

from taxdome_qa.retrieval.hybrid import HybridSearcher

DIM = 8


class FakeEmbedder:
    def __init__(self, vec: list[float]) -> None:
        self.vec = vec

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        return [self.vec for _ in texts]


@pytest.fixture()
def mini_index(tmp_path: Path) -> Path:
    """3 articles x 3 chunks; art0's three chunks share the one-hot(0) direction."""
    chunks = []
    vecs = np.zeros((9, DIM), dtype=np.float32)
    con = sqlite3.connect(tmp_path / "fts5.db")
    con.execute(
        "CREATE VIRTUAL TABLE chunks USING fts5("
        "chunk_id UNINDEXED, article_url UNINDEXED, title, category UNINDEXED, text)"
    )
    for a in range(3):
        for s in range(3):
            i = a * 3 + s
            cid = f"art{a}:{s}"
            url = f"https://help.taxdome.com/article/{a}"
            chunks.append(
                {"chunk_id": cid, "article_url": url, "title": f"Article {a}",
                 "sha256": "x", "category": "c", "locale": "en", "audience": "support"}
            )
            vecs[i] = np.eye(DIM)[i % 4]
            con.execute(
                "INSERT INTO chunks (chunk_id, article_url, title, category, text) "
                "VALUES (?,?,?,?,?)",
                (cid, url, f"Article {a}", "c", "password reset guide"),
            )
    con.commit()
    con.close()
    np.save(tmp_path / "vectors.npy", vecs)
    (tmp_path / "manifest.json").write_text(
        json.dumps({"chunk_count": 9, "page_count": 3, "chunks": chunks})
    )
    return tmp_path


def test_rrf_top5_and_max_2_per_article(mini_index: Path) -> None:
    searcher = HybridSearcher(mini_index, FakeEmbedder([1.0] + [0.0] * (DIM - 1)))
    result = searcher.search("password reset", 5)
    assert len(result.chunks) == 5
    assert result.chunks[0].chunk_id == "art0:0"  # top cosine + top BM25
    per_article: dict[str, int] = {}
    for c in result.chunks:
        per_article[c.article_url] = per_article.get(c.article_url, 0) + 1
    assert max(per_article.values()) <= 2, per_article
    assert result.top_cosine == pytest.approx(1.0, abs=1e-5)


def test_top_cosine_is_whole_index_absolute_relevance(mini_index: Path) -> None:
    # one-hot(7) is orthogonal to every chunk direction (i % 4 in 0..3)
    searcher = HybridSearcher(mini_index, FakeEmbedder([0.0] * 7 + [1.0]))
    result = searcher.search("password reset", 5)
    assert result.top_cosine == pytest.approx(0.0, abs=1e-5)


def test_sanitized_tokens_do_not_break_fts(mini_index: Path) -> None:
    searcher = HybridSearcher(mini_index, FakeEmbedder([1.0] + [0.0] * (DIM - 1)))
    result = searcher.search("[CLIENT_NAME] ([EMAIL], [PHONE]) asks password reset", 5)
    assert result.chunks, "bracketed sanitizer tokens must not crash FTS5 MATCH"
