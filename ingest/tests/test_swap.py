"""Unlocked unit tests for the anomaly guard + blue/green swap (task 2)."""

from __future__ import annotations

import json
from pathlib import Path

from ingest.swap import ARTIFACTS, guard_refuses, previous_page_count, swap


def test_guard_refuses_below_90_percent() -> None:
    assert guard_refuses(89, 100) is True
    assert guard_refuses(50, 100) is True


def test_guard_accepts_90_percent_and_above() -> None:
    assert guard_refuses(90, 100) is False
    assert guard_refuses(100, 100) is False


def test_guard_accepts_up_to_10_percent_silent_loss() -> None:
    # A7 named limit: a 9% drop passes.
    assert guard_refuses(91, 100) is False


def test_guard_no_previous_allows_first_build() -> None:
    assert guard_refuses(5, None) is False
    assert guard_refuses(5, 0) is False


def test_previous_page_count_prefers_active_index(tmp_path: Path) -> None:
    corpus = tmp_path / "corpus"
    index = tmp_path / "index"
    corpus.mkdir()
    index.mkdir()
    (corpus / "manifest.json").write_text(json.dumps({"page_count": 10}))
    (index / "manifest.json").write_text(json.dumps({"page_count": 99}))
    assert previous_page_count(index, corpus) == 99
    (index / "manifest.json").unlink()
    assert previous_page_count(index, corpus) == 10


def test_swap_promotes_staging(tmp_path: Path) -> None:
    staging = tmp_path / "staging"
    index = tmp_path / "index"
    staging.mkdir()
    for name in ARTIFACTS:
        (staging / name).write_bytes(b"green-" + name.encode())
    swap(staging, index)
    for name in ARTIFACTS:
        assert (index / name).read_bytes() == b"green-" + name.encode()
    assert not staging.exists()


def test_refused_rebuild_keeps_previous_index(tmp_path: Path) -> None:
    from ingest.__main__ import rebuild_snapshot

    corpus = tmp_path / "corpus"
    corpus.mkdir()
    # Minimal committed corpus + cache so a rebuild is possible offline.
    (corpus / "a.md").write_text("---\nurl: https://help.taxdome.com/a\ntitle: A\ncategory: C\n---\n\n# A\n\nbody text here")
    from ingest.chunk import chunk_corpus
    from ingest.index import build_manifest, resolve_vectors, write_index

    chunks, pages = chunk_corpus(corpus)
    manifest = build_manifest(chunks, pages)
    (corpus / "manifest.json").write_text(json.dumps(manifest))
    cache = {c.sha256: [0.0] * 1024 for c in chunks}
    vecs = resolve_vectors(chunks, cache)
    write_index(corpus / "seed", chunks, vecs, manifest)
    import shutil

    shutil.copyfile(corpus / "seed" / "vectors.npy", corpus / "embeddings.npy")

    index = tmp_path / "index"
    assert rebuild_snapshot(corpus, index) == 0
    before = {n: (index / n).read_bytes() for n in ARTIFACTS}
    # Poison the active manifest page_count x10 -> guard must refuse.
    poisoned = json.loads((index / "manifest.json").read_text())
    poisoned["page_count"] *= 10
    (index / "manifest.json").write_text(json.dumps(poisoned))
    rc = rebuild_snapshot(corpus, index)
    assert rc == 1
    for n in ("fts5.db", "vectors.npy"):
        assert (index / n).read_bytes() == before[n]
    assert json.loads((index / "manifest.json").read_text())["page_count"] == poisoned["page_count"]
