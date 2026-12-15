"""CLI: python -m ingest --source=snapshot|live.

snapshot: rebuild the index offline from the committed corpus + embeddings cache.
live:     Playwright crawl of help.taxdome.com (Docker); on challenge, exit non-zero
          without overwriting the committed snapshot (CI falls back to snapshot).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from ingest.chunk import chunk_corpus
from ingest.index import build_manifest, load_cache, resolve_vectors, write_index
from ingest.swap import guard_refuses, previous_page_count, swap
from ingest.workers_ai import WorkersAIClient

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / "corpus"
INDEX = CORPUS / "index"
STAGING = CORPUS / "index.staging"


def _client() -> WorkersAIClient | None:
    if os.environ.get("WORKERS_AI_API_TOKEN") or os.environ.get("CF_API_TOKEN"):
        return WorkersAIClient()
    return None


def rebuild_snapshot(corpus_dir: Path = CORPUS, index_dir: Path = INDEX) -> int:
    chunks, pages = chunk_corpus(corpus_dir)
    manifest = build_manifest(chunks, pages)
    cache = load_cache(corpus_dir)
    vectors = resolve_vectors(chunks, cache, _client())

    shutil.rmtree(STAGING, ignore_errors=True)
    write_index(STAGING, chunks, vectors, manifest)

    prev = previous_page_count(index_dir, corpus_dir)
    if guard_refuses(pages, prev):
        shutil.rmtree(STAGING, ignore_errors=True)
        print(
            f"swap refused: rebuild parsed {pages} non-empty articles, "
            f"below 90% of previous {prev}; previous index stays active",
            file=sys.stderr,
        )
        return 1
    swap(STAGING, index_dir)
    print(f"index rebuilt: chunk_count={len(chunks)} page_count={pages} dim={vectors.shape[1]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ingest")
    parser.add_argument("--source", choices=("snapshot", "live"), default="snapshot")
    parser.add_argument(
        "--limit", type=int, default=0, help="live mode: crawl only the first N known URLs (0 = all)"
    )
    args = parser.parse_args(argv)
    if args.source == "snapshot":
        return rebuild_snapshot()
    from ingest.crawl import run_live

    return run_live(CORPUS, INDEX, limit=args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
