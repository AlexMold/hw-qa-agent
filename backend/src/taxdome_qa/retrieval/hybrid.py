"""Hybrid retriever (task 6): FTS5 BM25 + bge-m3 cosine + RRF, top 5, <=2/article.

Index artifacts (corpus/index/, rebuilt by ingest): fts5.db, vectors.npy
(chunk_count x 1024 float32, positional vs manifest.json), manifest.json.
SearchResult.top_cosine is the max cosine over the WHOLE index - absolute
relevance for the abstention gate, not RRF rank (R5.S2).
"""

from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np

from taxdome_qa.ports import Chunk, Embedder, SearchResult

RRF_K = 60
CANDIDATES = 50
MAX_PER_ARTICLE = 2
_WORD = re.compile(r"[A-Za-z0-9]+")


class HybridSearcher:
    def __init__(self, index_dir: Path, embedder: Embedder) -> None:
        self.index_dir = index_dir
        self.embedder = embedder
        self._norm: np.ndarray | None = None
        self._meta: list[dict[str, Any]] = []
        self._row_of: dict[str, int] = {}

    def _load(self) -> np.ndarray:
        if self._norm is None:
            vectors: np.ndarray = np.load(self.index_dir / "vectors.npy")
            norms = np.linalg.norm(vectors, axis=1, keepdims=True)
            norms[norms == 0] = 1.0
            self._norm = vectors / norms
            manifest = json.loads((self.index_dir / "manifest.json").read_text())
            self._meta = manifest["chunks"]
            self._row_of = {c["chunk_id"]: i for i, c in enumerate(self._meta)}
        return self._norm

    def preload(self) -> None:
        """Load the index at boot so the first request skips the load (R6.S2)."""
        self._load()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(f"file:{self.index_dir / 'fts5.db'}?mode=ro", uri=True)

    def _fts(self, query: str) -> list[str]:
        """BM25 ranking over quoted alphanumeric words (raw question text is never
        passed to MATCH: sanitized tokens carry brackets/parens that break FTS5)."""
        words = _WORD.findall(query)[:16]
        if not words:
            return []
        match = " OR ".join(f'"{w}"' for w in words)
        con = self._connect()
        try:
            rows = con.execute(
                "SELECT chunk_id FROM chunks WHERE chunks MATCH ? ORDER BY bm25(chunks) LIMIT ?",
                (match, CANDIDATES),
            ).fetchall()
            return [str(r[0]) for r in rows]
        finally:
            con.close()

    def _texts(self, chunk_ids: list[str]) -> dict[str, dict[str, str]]:
        if not chunk_ids:
            return {}
        con = self._connect()
        try:
            placeholders = ",".join("?" * len(chunk_ids))
            rows = con.execute(
                "SELECT chunk_id, article_url, title, text FROM chunks "
                f"WHERE chunk_id IN ({placeholders})",
                chunk_ids,
            ).fetchall()
            return {
                str(r[0]): {"article_url": str(r[1]), "title": str(r[2]), "text": str(r[3])}
                for r in rows
            }
        finally:
            con.close()

    def search(self, query: str, limit: int = 5) -> SearchResult:
        norm = self._load()
        qvec = np.asarray(self.embedder.embed([query])[0], dtype=np.float32)
        qnorm = float(np.linalg.norm(qvec)) or 1.0
        cos: np.ndarray = norm @ (qvec / qnorm)
        top_cosine = float(cos.max())

        scores: dict[str, float] = {}
        for rank, idx in enumerate(np.argsort(-cos)[:CANDIDATES], start=1):
            cid = str(self._meta[int(idx)]["chunk_id"])
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (RRF_K + rank)
        for rank, cid in enumerate(self._fts(query), start=1):
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (RRF_K + rank)

        ranked = sorted(scores, key=lambda c: (-scores[c], -float(cos[self._row_of[c]])))
        picked: list[str] = []
        per_article: dict[str, int] = {}
        for cid in ranked:
            url = str(self._meta[self._row_of[cid]]["article_url"])
            if per_article.get(url, 0) >= MAX_PER_ARTICLE:
                continue
            picked.append(cid)
            per_article[url] = per_article.get(url, 0) + 1
            if len(picked) >= limit:
                break

        texts = self._texts(picked)
        chunks = [
            Chunk(
                chunk_id=cid,
                article_url=texts[cid]["article_url"],
                title=texts[cid]["title"],
                text=texts[cid]["text"],
                cosine=float(cos[self._row_of[cid]]),
            )
            for cid in picked
        ]
        return SearchResult(chunks=chunks, top_cosine=top_cosine)
