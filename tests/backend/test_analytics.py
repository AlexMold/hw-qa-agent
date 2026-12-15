"""R7.S3 analytics export (CLI) and 30-day retention.

Scenario: [R7.S3]
Export runs as a real subprocess against the REAL seeded SQLite store.
Coined CLI contract: `python -m eval.export_events --format jsonl|csv` prints the
export to stdout. Retention is a nightly Worker cron (not a CLI entrypoint), so
its locked evidence is docs/evidence/retention.json (before/after row counts).
"""

from __future__ import annotations

import json
import os
import subprocess

from harness import EVIDENCE, REPO, VENV_PY, db_connect

COLUMNS = {"question_hash", "topics", "abstained", "top_score", "cited_urls", "cost", "latency_ms"}


def _seed_events(db) -> None:
    con = db_connect(db)
    con.execute(
        "INSERT INTO query_events (id, question_hash, topics, abstained, top_score, "
        "cited_urls, cost, latency_ms, created_at) VALUES "
        "('e1', 'hash1', 'payments', 0, 0.91, '[\"https://help.taxdome.com/a\"]', 1600, 800, "
        "datetime('now'))"
    )
    con.commit()
    con.close()


def test_r7_s3_export_jsonl_and_csv(db) -> None:
    """[R7.S3] query_events export as JSONL and CSV with the required columns."""
    _seed_events(db)
    env = dict(os.environ, D1_LOCAL_PATH=str(db))
    for fmt in ("jsonl", "csv"):
        proc = subprocess.run(
            [str(VENV_PY), "-m", "eval.export_events", "--format", fmt],
            cwd=REPO,
            env=env,
            capture_output=True,
            text=True,
            timeout=45,
        )
        assert proc.returncode == 0, (
            f"export ({fmt}) missing behavior: exit {proc.returncode}: "
            f"{(proc.stderr or proc.stdout)[-300:]}"
        )
        out = proc.stdout.strip()
        assert out, f"empty {fmt} export"
        if fmt == "jsonl":
            rows = [json.loads(line) for line in out.splitlines()]
            assert rows and COLUMNS <= set(rows[0]), f"JSONL columns missing: {rows[0]}"
            assert rows[0]["question_hash"] == "hash1"
        else:
            header = out.splitlines()[0]
            assert COLUMNS <= {c.strip() for c in header.split(",")}, f"CSV header: {header}"


def test_r7_s3_retention_evidence() -> None:
    """[R7.S3] nightly retention deletes rows older than 30 days from all six tables.

    Evidence contract (docs/evidence/retention.json):
    {cutoff_days: 30, before: {sessions,turns,traces,spans,feedback,query_events},
     after: {...}, old_deleted: true, recent_kept: true}
    """
    path = EVIDENCE / "retention.json"
    assert path.exists(), "retention evidence missing (nightly cron run not recorded)"
    ev = json.loads(path.read_text())
    assert ev["cutoff_days"] == 30
    tables = {"sessions", "turns", "traces", "spans", "feedback", "query_events"}
    assert tables <= set(ev["before"]) and tables <= set(ev["after"])
    assert ev["old_deleted"] is True, "rows older than 30 days must be deleted"
    assert ev["recent_kept"] is True, "recent rows must survive retention"
    assert any(ev["after"][t] < ev["before"][t] for t in tables), "no old rows were deleted"
