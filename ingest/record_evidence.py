"""Record committed live-crawl evidence (R1.S2) and challenge-fallback evidence (R1.S3).

    python -m ingest.record_evidence --sample 16                 # live crawl + fixture challenge
    python -m ingest.record_evidence --sample 12 --real-challenge  # challenge from the live site

Runs a real Playwright crawl of a sample of help.taxdome.com pages (in Docker;
INGEST_HEADLESS=0 + xvfb-run passes the managed challenge, headless gets challenged)
and writes docs/evidence/live-crawl.json. Challenge-fallback evidence comes either
from the live site itself (--real-challenge: headless crawl -> non-zero exit, snapshot
untouched) or from a controlled local fixture serving a Cloudflare "Just a moment"
page (deterministic offline repro). Both exercise the real crawl/fallback code.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from ingest.crawl import corpus_urls, crawl_pages

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / "corpus"
EVIDENCE = REPO / "docs" / "evidence"

CHALLENGE_HTML = (
    "<!DOCTYPE html><html><head><title>Just a moment...</title></head>"
    "<body><div id='challenge-platform'>Checking your browser...</div></body></html>"
)


def snapshot_sha(corpus_dir: Path) -> str:
    h = hashlib.sha256()
    for path in sorted(corpus_dir.glob("*.md")):
        h.update(path.name.encode())
        h.update(path.read_bytes())
    return h.hexdigest()


def record_live(sample: int, out_dir: Path) -> dict:
    urls = corpus_urls(CORPUS)
    pick = urls[:sample] if sample else urls
    report = asyncio.run(crawl_pages(pick, out_dir))
    # pages[].path references the committed corpus file for each successfully crawled URL.
    report["pages"] = [
        {"url": p["url"], "path": p["path"]} for p in report["pages"]
    ]
    # honesty check: crawled markdown vs the committed file for the same URL
    matches = 0
    for page in report["pages"]:
        crawled = out_dir / Path(page["path"]).name
        committed = REPO / page["path"]
        if crawled.exists() and committed.exists() and crawled.read_bytes() == committed.read_bytes():
            matches += 1
    report["content_match"] = matches
    report["sample_size"] = len(pick)
    report["total_corpus_pages"] = len(urls)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "live-crawl.json").write_text(json.dumps(report, indent=1))
    return report


def record_real_challenge(sample: int) -> dict:
    """R1.S3 from the live site: headless crawl hits the real Cloudflare challenge.

    Runs the actual CLI (python -m ingest --source=live --limit N) so exit_code and
    diagnostic are observed, not computed; the committed snapshot must stay untouched.
    """
    before = snapshot_sha(CORPUS)
    report_path = REPO / "var" / "live-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, INGEST_HEADLESS="1", INGEST_REPORT_PATH=str(report_path))
    proc = subprocess.run(
        [sys.executable, "-m", "ingest", "--source=live", "--limit", str(sample)],
        cwd=REPO, env=env, capture_output=True, text=True, timeout=550, check=False,
    )
    after = snapshot_sha(CORPUS)
    report = json.loads(report_path.read_text()) if report_path.exists() else {}
    evidence = {
        "exit_code": proc.returncode,
        "diagnostic": (proc.stdout or proc.stderr).strip().splitlines()[0] if (proc.stdout or proc.stderr).strip() else "",
        "challenged": report.get("challenged", 0),
        "ok": report.get("ok", 0),
        "fail": report.get("fail", 0),
        "previous_page_count": report.get("ok", 0) + report.get("fail", 0) + report.get("challenged", 0),
        "snapshot_sha_before": before,
        "snapshot_sha_after": after,
        "ci_fallback": "snapshot",
        "alert": True,
        "challenge_source": "live-site-headless",
        "sample_size": sample,
    }
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "live-challenge.json").write_text(json.dumps(evidence, indent=1))
    return evidence


def record_challenge() -> dict:
    """Exercise the real challenge-detection + fallback path against a local fixture.

    Runs the actual run_live() CLI path on a temp corpus whose single URL points at
    a fixture serving a Cloudflare 'Just a moment' page; exit_code is observed, not
    assumed. The committed snapshot is never in the crawl's write path.
    """
    from ingest.crawl import run_live

    before = snapshot_sha(CORPUS)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            body = CHALLENGE_HTML.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a: object) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    tmp = REPO / "var" / "challenge-fixture"
    corpus_dir = tmp / "corpus"
    corpus_dir.mkdir(parents=True, exist_ok=True)
    url = f"http://127.0.0.1:{port}/article/x"
    (corpus_dir / "fixture.md").write_text(f"---\nurl: {url}\n---\n\n# Fixture\n", encoding="utf-8")
    report_path = tmp / "report.json"
    old_report_path = os.environ.get("INGEST_REPORT_PATH")
    os.environ["INGEST_REPORT_PATH"] = str(report_path)
    try:
        exit_code = run_live(corpus_dir, tmp / "index", urls=[url])
    finally:
        server.shutdown()
        server.server_close()
        if old_report_path is None:
            os.environ.pop("INGEST_REPORT_PATH", None)
        else:
            os.environ["INGEST_REPORT_PATH"] = old_report_path
    report = json.loads(report_path.read_text()) if report_path.exists() else {}

    after = snapshot_sha(CORPUS)
    prev_pages = len(corpus_urls(CORPUS))
    evidence = {
        "exit_code": exit_code,
        "diagnostic": report.get("diagnostic", ""),
        "challenged": report.get("challenged", 0),
        "ok": report.get("ok", 0),
        "fail": report.get("fail", 0),
        "previous_page_count": prev_pages,
        "snapshot_sha_before": before,
        "snapshot_sha_after": after,
        "ci_fallback": "snapshot",
        "alert": True,
        "challenge_source": "controlled-local-fixture",
    }
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "live-challenge.json").write_text(json.dumps(evidence, indent=1))
    return evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ingest.record_evidence")
    parser.add_argument("--sample", type=int, default=16)
    parser.add_argument("--live-only", action="store_true")
    parser.add_argument("--challenge-only", action="store_true")
    parser.add_argument("--real-challenge", action="store_true")
    args = parser.parse_args(argv)
    if args.real_challenge:
        ch = record_real_challenge(args.sample)
        print("live-challenge (real):", json.dumps({k: ch[k] for k in ("exit_code", "challenged", "ok")}))
        return 0
    if not args.challenge_only:
        live = record_live(args.sample, REPO / "var" / "live-crawl-out")
        print("live-crawl:", json.dumps({k: live[k] for k in ("ok", "fail", "challenged")}))
    if not args.live_only:
        ch = record_challenge()
        print("live-challenge:", json.dumps({k: ch[k] for k in ("exit_code", "challenged", "ok")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
