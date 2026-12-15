"""Blue/green index swap with an anomaly guard (R2).

A rebuild that parses fewer non-empty articles than 90% of the previous manifest is
refused: the staging index is discarded and the previous active index stays untouched.
A7 named limit: the guard accepts up to 10% silent article loss (a 9% drop passes).
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

MIN_RATIO = 0.9
ARTIFACTS = ("fts5.db", "vectors.npy", "manifest.json")


def previous_page_count(index_dir: Path, corpus_dir: Path) -> int | None:
    """Active index manifest if present, else the committed ground-truth manifest."""
    for path in (index_dir / "manifest.json", corpus_dir / "manifest.json"):
        if path.exists():
            return int(json.loads(path.read_text())["page_count"])
    return None


def guard_refuses(new_pages: int, prev_pages: int | None) -> bool:
    if prev_pages is None or prev_pages <= 0:
        return False
    return new_pages < MIN_RATIO * prev_pages


def swap(staging_dir: Path, index_dir: Path) -> None:
    """Promote the staged green index to active (replace each artifact)."""
    index_dir.mkdir(parents=True, exist_ok=True)
    for name in ARTIFACTS:
        src = staging_dir / name
        dst = index_dir / name
        shutil.copyfile(src, dst)
    shutil.rmtree(staging_dir, ignore_errors=True)
