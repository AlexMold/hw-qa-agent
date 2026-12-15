"""Unlocked unit tests for ingestion (task 1). The locked oracle is tests/cli/test_ingest.py."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ingest.chunk import chunk_corpus, chunk_page, parse_frontmatter
from ingest.index import build_manifest

REPO = Path(__file__).resolve().parents[2]
CORPUS = REPO / "corpus"


def test_frontmatter_parse() -> None:
    fm, body = parse_frontmatter("---\nurl: https://x/y\ntitle: T\n---\n\n# H\n\nbody")
    assert fm["url"] == "https://x/y"
    assert fm["title"] == "T"
    assert body.startswith("# H")


def test_chunk_determinism() -> None:
    a, pa = chunk_corpus(CORPUS)
    b, pb = chunk_corpus(CORPUS)
    assert pa == pb
    assert [c.sha256 for c in a] == [c.sha256 for c in b]
    assert all(len(c.sha256) == 64 for c in a)
    assert all(c.locale == "en" and c.audience == "support" for c in a)


def test_chunk_metadata_complete() -> None:
    chunks, _ = chunk_corpus(CORPUS)
    for c in chunks[:50]:
        assert c.chunk_id and c.article_url and c.title and c.category


def test_large_section_windows_overlap() -> None:
    text = "---\nurl: https://x/y\ntitle: T\n---\n\n# H\n\n" + ("word " * 1200)
    chunks = chunk_page("slug", text)
    assert len(chunks) > 1
    assert all(len(c.text) <= 2200 for c in chunks)


def test_snapshot_rebuild_matches_committed_manifest(tmp_path: Path) -> None:
    from ingest.__main__ import rebuild_snapshot

    index_dir = tmp_path / "index"
    rc = rebuild_snapshot(CORPUS, index_dir)
    assert rc == 0
    truth = json.loads((CORPUS / "manifest.json").read_text())
    built = json.loads((index_dir / "manifest.json").read_text())
    assert built["chunk_count"] == truth["chunk_count"]
    assert {c["sha256"] for c in built["chunks"]} == {c["sha256"] for c in truth["chunks"]}
    vecs = np.load(index_dir / "vectors.npy")
    assert vecs.shape == (truth["chunk_count"], 1024)
    assert vecs.dtype == np.float32
    assert (index_dir / "fts5.db").stat().st_size > 0


def test_manifest_builder() -> None:
    chunks, pages = chunk_corpus(CORPUS)
    m = build_manifest(chunks, pages)
    assert m["chunk_count"] == len(chunks)
    assert m["page_count"] == pages
