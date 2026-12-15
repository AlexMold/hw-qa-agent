"""Regenerate the committed embeddings cache (production step, needs a Workers AI token).

    WORKERS_AI_API_TOKEN=... CF_ACCOUNT_ID=... python -m ingest.build_cache

Chunks the committed corpus, embeds every chunk via bge-m3 (1024d) and writes
corpus/manifest.json (ground truth) + corpus/embeddings.npy (positional cache).
Snapshot rebuilds then reuse this cache offline; only changed chunks re-embed.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ingest.chunk import chunk_corpus
from ingest.index import DIM, build_manifest
from ingest.workers_ai import WorkersAIClient

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / "corpus"


def build_cache(corpus_dir: Path = CORPUS, batch: int = 64) -> dict:
    chunks, pages = chunk_corpus(corpus_dir)
    manifest = build_manifest(chunks, pages)
    client = WorkersAIClient()
    vectors = np.zeros((len(chunks), DIM), dtype=np.float32)
    for start in range(0, len(chunks), batch):
        idxs = list(range(start, min(start + batch, len(chunks))))
        vecs = client.embed([chunks[i].text for i in idxs])
        for i, vec in zip(idxs, vecs, strict=True):
            vectors[i] = np.asarray(vec, dtype=np.float32)
        print(f"embedded {min(start + batch, len(chunks))}/{len(chunks)}", flush=True)
    (corpus_dir / "manifest.json").write_text(json.dumps(manifest, indent=1))
    np.save(corpus_dir / "embeddings.npy", vectors)
    return {"chunk_count": len(chunks), "page_count": pages, "dim": DIM}


if __name__ == "__main__":
    print(build_cache())
