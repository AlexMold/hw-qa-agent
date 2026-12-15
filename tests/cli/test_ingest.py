"""Corpus ingestion: two-mode rebuild, challenge fallback, anomaly guard.

Scenarios: [R1.S1] [R1.S2] [R1.S3] [R2.S1]

GREENFIELD RED-VALIDITY: ingest/ does not exist yet. Every CLI call runs as a
subprocess; the test asserts on the exit code / produced artifacts, so the RED
reads as "behavior missing", never as an ImportError raised inside the test.

Long-running live crawls cannot fit the 60 s suite bound; their locked evidence
is a committed run report (docs/evidence/*.json) plus the artifact checks below.
This evidence pattern is sanctioned by tasks.md for CF-observed scenarios and is
reported as a test-design decision in test-author-stop-1.md.

Coined artifact contract:
- rebuild output: corpus/index/{fts5.db, vectors.npy, manifest.json}
- committed ground truth: corpus/manifest.json
  {chunk_count, page_count, chunks:[{chunk_id, article_url, sha256, title,
   category, locale, audience}]}
"""

from __future__ import annotations

import json
import os
import subprocess

from harness import EVIDENCE, GOLD_MANIFEST, INDEX_DIR, REPO, VENV_PY, read_npy


def _run_ingest(source: str, timeout: int = 55) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if "API" not in k and "TOKEN" not in k}
    return subprocess.run(
        [str(VENV_PY), "-m", "ingest", f"--source={source}"],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def test_r1_s1_snapshot_rebuild_offline() -> None:
    """[R1.S1] snapshot rebuild on a clean checkout with no API key: exit 0,
    fts5.db + vectors.npy + manifest.json rebuilt, chunk count + per-chunk sha256
    match the committed manifest, metadata complete (resolves A-05)."""
    proc = _run_ingest("snapshot")
    assert proc.returncode == 0, (
        f"snapshot rebuild missing behavior: exit {proc.returncode}: "
        f"{(proc.stderr or proc.stdout)[-400:]}"
    )
    for name in ("fts5.db", "vectors.npy", "manifest.json"):
        assert (INDEX_DIR / name).exists(), f"rebuild artifact missing: {name}"
    assert (INDEX_DIR / "fts5.db").stat().st_size > 0

    assert GOLD_MANIFEST.exists(), "committed ground-truth manifest corpus/manifest.json missing"
    truth = json.loads(GOLD_MANIFEST.read_text())
    built = json.loads((INDEX_DIR / "manifest.json").read_text())
    assert built["chunk_count"] == truth["chunk_count"], (
        f"chunk count {built['chunk_count']} != committed {truth['chunk_count']} (A-05)"
    )
    truth_sha = {c["sha256"] for c in truth["chunks"]}
    built_sha = {c["sha256"] for c in built["chunks"]}
    assert built_sha == truth_sha, "per-chunk sha256 must match the committed manifest"
    for chunk in built["chunks"]:
        assert len(chunk["sha256"]) == 64
        assert chunk["locale"] == "en"
        assert chunk["audience"] == "support"
        for field in ("chunk_id", "article_url", "title", "category"):
            assert chunk.get(field), f"chunk metadata missing: {field}"
    shape, _ = read_npy(INDEX_DIR / "vectors.npy")
    assert shape == (built["chunk_count"], 1024), f"bge-m3 vectors shape wrong: {shape}"


def test_r1_s2_live_crawl_evidence() -> None:
    """[R1.S2] live crawl through a real browser session: markdown + frontmatter
    per page, ok/fail/challenged counts.

    Evidence contract (docs/evidence/live-crawl.json):
    {browser: "playwright", docker: true, ok: >0, fail: int, challenged: int,
     pages: [{url, path}]} - path points at a committed corpus markdown file.
    """
    path = EVIDENCE / "live-crawl.json"
    assert path.exists(), "live crawl evidence missing (no recorded browser run)"
    ev = json.loads(path.read_text())
    assert ev["browser"] == "playwright" and ev["docker"] is True
    assert ev["ok"] > 0, "live crawl must fetch pages"
    for key in ("fail", "challenged"):
        assert isinstance(ev[key], int), f"report must count {key}"
    assert ev["pages"], "page list missing"
    sample = REPO / ev["pages"][0]["path"]
    assert sample.exists(), f"crawled markdown missing: {sample}"
    text = sample.read_text()
    assert text.startswith("---"), "page must carry frontmatter"
    assert "url:" in text.split("---")[1], "frontmatter must carry the source url"


def test_r1_s3_live_challenge_fallback_evidence() -> None:
    """[R1.S3] challenged crawl -> non-zero exit + diagnostic, snapshot untouched,
    CI falls back to snapshot with an alert.

    Evidence contract (docs/evidence/live-challenge.json):
    {exit_code: !=0, diagnostic: str, challenged: int, ok: int,
     snapshot_sha_before, snapshot_sha_after (equal), ci_fallback: "snapshot",
     alert: true}
    """
    path = EVIDENCE / "live-challenge.json"
    assert path.exists(), "challenge-fallback evidence missing"
    ev = json.loads(path.read_text())
    assert ev["exit_code"] != 0, "challenged crawl must exit non-zero"
    assert ev["diagnostic"], "a diagnostic must be reported"
    assert ev["challenged"] > 0 or ev["ok"] < ev.get("previous_page_count", ev["ok"] + 1)
    assert ev["snapshot_sha_before"] == ev["snapshot_sha_after"], "snapshot must NOT be overwritten"
    assert ev["ci_fallback"] == "snapshot" and ev["alert"] is True
    nightly = REPO / ".github" / "workflows" / "nightly.yml"
    assert nightly.exists(), "nightly workflow missing"
    assert "source=snapshot" in nightly.read_text(), "CI must fall back to snapshot mode"


def test_r2_s1_anomaly_guard_refuses_bad_swap(index_ready) -> None:
    """[R2.S1] rebuild parsing < 90% of the previous manifest's articles -> the
    blue/green swap is refused and the previous index stays active.

    Trigger uses only spec'd behavior: poison the PREVIOUS manifest's page_count
    (x10), then run a normal snapshot rebuild - the guard must refuse the swap.
    """
    assert index_ready is not None, "corpus index missing - snapshot rebuild behavior absent"
    manifest_path = INDEX_DIR / "manifest.json"
    fts = INDEX_DIR / "fts5.db"
    vec = INDEX_DIR / "vectors.npy"
    before_manifest = manifest_path.read_bytes()
    before_fts = fts.read_bytes()
    before_vec = vec.read_bytes()
    try:
        poisoned = json.loads(before_manifest)
        poisoned["page_count"] = poisoned["page_count"] * 10
        manifest_path.write_text(json.dumps(poisoned))
        proc = _run_ingest("snapshot")
        # exit code is not fixed by the spec; the observable is the refused swap
        assert fts.read_bytes() == before_fts, "degraded rebuild must not swap fts5.db"
        assert vec.read_bytes() == before_vec, "degraded rebuild must not swap vectors.npy"
        after = json.loads(manifest_path.read_text())
        assert after["page_count"] == poisoned["page_count"], (
            "previous manifest must stay active when the swap is refused"
        )
        assert proc.returncode != 0 or "refus" in (proc.stdout + proc.stderr).lower(), (
            "refusal must be reported (non-zero exit or diagnostic)"
        )
    finally:
        manifest_path.write_bytes(before_manifest)
        fts.write_bytes(before_fts)
        vec.write_bytes(before_vec)
