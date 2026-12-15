"""Index artifacts: FTS5 table + vectors.npy (float32) + manifest.json.

The committed embeddings cache (corpus/embeddings.npy aligned to corpus/manifest.json)
lets a snapshot rebuild reuse vectors offline by chunk sha256; only changed/new chunks
hit Workers AI.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import numpy as np

from ingest.chunk import Chunk
from ingest.workers_ai import WorkersAIClient

DIM = 1024


def build_manifest(chunks: list[Chunk], page_count: int) -> dict:
    return {
        "chunk_count": len(chunks),
        "page_count": page_count,
        "chunks": [c.meta() for c in chunks],
    }


def load_cache(corpus_dir: Path) -> dict[str, list[float]]:
    """sha256 -> vector from the committed manifest + embeddings.npy (positional)."""
    manifest_path = corpus_dir / "manifest.json"
    cache_path = corpus_dir / "embeddings.npy"
    if not manifest_path.exists() or not cache_path.exists():
        return {}
    manifest = json.loads(manifest_path.read_text())
    vecs = np.load(cache_path)
    cache: dict[str, list[float]] = {}
    for i, chunk in enumerate(manifest["chunks"]):
        if i < len(vecs):
            cache[chunk["sha256"]] = vecs[i].tolist()
    return cache


def resolve_vectors(
    chunks: list[Chunk],
    cache: dict[str, list[float]],
    client: WorkersAIClient | None = None,
    batch: int = 64,
) -> np.ndarray:
    """Reuse cached vectors by sha256; embed cache misses via Workers AI (batched)."""
    out = np.zeros((len(chunks), DIM), dtype=np.float32)
    missing: list[int] = []
    for i, chunk in enumerate(chunks):
        vec = cache.get(chunk.sha256)
        if vec is not None and len(vec) == DIM:
            out[i] = np.asarray(vec, dtype=np.float32)
        else:
            missing.append(i)
    if missing:
        if client is None:
            raise RuntimeError(
                f"{len(missing)} chunks have no cached embedding and no Workers AI token; "
                "snapshot rebuild requires a complete committed cache"
            )
        for start in range(0, len(missing), batch):
            idxs = missing[start : start + batch]
            vecs = client.embed([chunks[i].text for i in idxs])
            for i, vec in zip(idxs, vecs, strict=True):
                out[i] = np.asarray(vec, dtype=np.float32)
    return out


def write_index(out_dir: Path, chunks: list[Chunk], vectors: np.ndarray, manifest: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    # FTS5 full-text table (BM25 retrieval in the qa-service).
    db_path = out_dir / "fts5.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    try:
        con.execute(
            "CREATE VIRTUAL TABLE chunks USING fts5("
            "chunk_id UNINDEXED, article_url UNINDEXED, title, category UNINDEXED, text)"
        )
        con.executemany(
            "INSERT INTO chunks (chunk_id, article_url, title, category, text) VALUES (?,?,?,?,?)",
            [(c.chunk_id, c.article_url, c.title, c.category, c.text) for c in chunks],
        )
        con.commit()
    finally:
        con.close()
    np.save(out_dir / "vectors.npy", vectors.astype(np.float32))
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1))
