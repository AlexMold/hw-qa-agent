"""Deterministic markdown chunking on h1-h3 boundaries (~1800 chars, ~350 overlap).

Ground truth for the differential test is the committed corpus: a snapshot rebuild
must reproduce the committed manifest's chunk count and per-chunk sha256 exactly.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

TARGET = 1800
OVERLAP = 350
_HEADING = re.compile(r"(?m)^(#{1,3})\s+(.*)$")


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    article_url: str
    text: str
    title: str
    category: str
    locale: str = "en"
    audience: str = "support"

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()

    def meta(self) -> dict[str, str]:
        return {
            "chunk_id": self.chunk_id,
            "article_url": self.article_url,
            "sha256": self.sha256,
            "title": self.title,
            "category": self.category,
            "locale": self.locale,
            "audience": self.audience,
        }


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Split the leading --- block into a key/value dict and the markdown body."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    fm: dict[str, str] = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            key, _, val = line.partition(":")
            fm[key.strip()] = val.strip()
    body = text[end + 4 :].lstrip("\n")
    return fm, body


def _windows(text: str) -> list[str]:
    """Split an over-long section into ~TARGET windows with ~OVERLAP overlap."""
    if len(text) <= TARGET:
        return [text]
    step = TARGET - OVERLAP
    out: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + TARGET, n)
        if end < n:
            brk = text.rfind("\n", start + step, end)
            if brk <= start:
                brk = text.rfind(" ", start + step, end)
            if brk > start:
                end = brk
        piece = text[start:end].strip()
        if piece:
            out.append(piece)
        if end >= n:
            break
        start += step
    return out


def chunk_page(slug: str, text: str) -> list[Chunk]:
    """Chunk one markdown page on h1-h3 sections; large sections get overlap windows."""
    fm, body = parse_frontmatter(text)
    url = fm.get("url") or fm.get("source") or ""
    title = fm.get("title") or slug
    category = fm.get("category") or "-"
    if not body.strip():
        return []

    # Section boundaries at h1-h3 headings; each section keeps its heading line.
    marks = [(m.start(), m.group(0)) for m in _HEADING.finditer(body)]
    sections: list[str] = []
    if not marks:
        sections = [body.strip()]
    else:
        if marks[0][0] > 0:
            lead = body[: marks[0][0]].strip()
            if lead:
                sections.append(lead)
        for i, (pos, _heading) in enumerate(marks):
            stop = marks[i + 1][0] if i + 1 < len(marks) else len(body)
            sec = body[pos:stop].strip()
            if sec:
                sections.append(sec)

    chunks: list[Chunk] = []
    seq = 0

    def emit(text: str) -> None:
        nonlocal seq
        text = text.strip()
        if not text:
            return
        chunks.append(
            Chunk(
                chunk_id=f"{slug}:{seq}",
                article_url=url,
                text=text,
                title=title,
                category=category,
            )
        )
        seq += 1

    # Greedily pack heading sections into ~TARGET chunks, carrying ~OVERLAP tail
    # across chunk boundaries; an over-long single section is window-split.
    buf = ""
    for sec in sections:
        if len(sec) > TARGET:
            emit(buf)
            buf = ""
            for window in _windows(sec):
                emit(window)
            continue
        if buf and len(buf) + 2 + len(sec) > TARGET:
            tail = buf[-OVERLAP:]
            emit(buf)
            buf = tail + "\n\n" + sec
        else:
            buf = f"{buf}\n\n{sec}" if buf else sec
    emit(buf)
    return chunks


def chunk_corpus(corpus_dir: Path) -> tuple[list[Chunk], int]:
    """Chunk every committed markdown page (sorted, deterministic). Returns (chunks, page_count)."""
    chunks: list[Chunk] = []
    pages = 0
    for path in sorted(corpus_dir.glob("*.md")):
        page_chunks = chunk_page(path.stem, path.read_text(encoding="utf-8"))
        if page_chunks:
            pages += 1
            chunks.extend(page_chunks)
    return chunks, pages
