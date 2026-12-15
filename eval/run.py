"""Gold-set eval runner (task 10, R9): `python -m eval.run`.

Modes:
- `--local` (default evidence path): runs the REAL pipeline in-process against
  the committed index with LIVE Workers AI (chat + embeddings + judge) via the
  environment token (CF_API_TOKEN / CLOUDFLARE_API_TOKEN + CF_ACCOUNT_ID) and a
  local SQLite store. No server needed.
- `--base-url URL`: runs against a deployed/local HTTP service (login with
  DEMO_PASSWORD, POST /api/chat SSE).
- `--calibrate`: tunes the abstention cosine threshold on the labelled
  calibration split (eval/gold/calibration.jsonl, DISJOINT from the gold 60)
  and writes docs/evidence/calibration.json. Never tunes on the gold set.

Gate (R9.S2): exit 0 iff acceptable >= 0.85, citation precision >= 0.90
(denominator 50), abstention >= 9/10, advisory coverage = 1.0 on sensitive.
The human spot check (eval/gold/spot-check.json, authored outside the run) is
reported but never affects the exit code.

Quality switch (R9.S3, D015): set CHAT_MODEL=@cf/openai/gpt-oss-120b in the
environment and re-run; the report then carries switched_via=env, rerun=true.
"""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from eval.judge import JUDGE_MODEL, RUBRIC_VERSION, JudgeError, judge_answer
from eval.metrics import PRICE_PER_M, compute_metrics, token_cost
from taxdome_qa.llm.workers_ai import DEFAULT_CHAT_MODEL, DEFAULT_FALLBACK_MODEL, WorkersAI
from taxdome_qa.ports import SearchResult
from taxdome_qa.rag.breaker import Breakers, CircuitBreaker, GuardedChat, GuardedEmbedder
from taxdome_qa.rag.guardian import ADVISORY
from taxdome_qa.rag.pipeline import DEFAULT_THRESHOLD, SYSTEM_PROMPT, Pipeline, TurnContext
from taxdome_qa.rag.sanitize import sanitize
from taxdome_qa.retrieval.hybrid import HybridSearcher
from taxdome_qa.store.d1 import D1Store

REPO = Path(__file__).resolve().parents[1]
GOLD = REPO / "eval" / "gold" / "questions.jsonl"
CALIBRATION = REPO / "eval" / "gold" / "calibration.jsonl"
SPOT_CHECK = REPO / "eval" / "gold" / "spot-check.json"
EVIDENCE = REPO / "docs" / "evidence"
INDEX_DIR = REPO / "corpus" / "index"
QUALITY_SWITCH_MODEL = "@cf/openai/gpt-oss-120b"
EMBED_MODEL = "@cf/baai/bge-m3"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _enc() -> Any:
    import tiktoken

    return tiktoken.get_encoding("cl100k_base")


def ntokens(text: str) -> int:
    return len(_enc().encode(text))


class TimingSearcher:
    """Wraps the real searcher; records per-thread latency + last result so the
    runner can report retrieval p95 and reconstruct the chat input for cost."""

    def __init__(self, inner: HybridSearcher) -> None:
        self.inner = inner
        self._local = threading.local()

    def search(self, query: str, limit: int) -> SearchResult:
        t0 = time.monotonic()
        result = self.inner.search(query, limit)
        self._local.last_ms = (time.monotonic() - t0) * 1000
        self._local.last_result = result
        return result

    @property
    def last_ms(self) -> float:
        return getattr(self._local, "last_ms", 0.0)

    @property
    def last_result(self) -> SearchResult | None:
        return getattr(self._local, "last_result", None)


def parse_sse_events(raw: list[tuple[float, str]]) -> dict[str, Any]:
    """Fold timestamped SSE strings into {sources, tokens, abstention, error, done, ttft_ms}."""
    out: dict[str, Any] = {"tokens": [], "ttft_ms": None}
    t0 = raw[0][0] if raw else time.monotonic()
    for ts, block in raw:
        event, data = "message", None
        for line in block.splitlines():
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                try:
                    data = json.loads(line[5:].strip())
                except json.JSONDecodeError:
                    data = line[5:].strip()
        if event == "token" and isinstance(data, dict):
            if out["ttft_ms"] is None:
                out["ttft_ms"] = (ts - t0) * 1000
            out["tokens"].append(data.get("text", ""))
        elif event in ("sources", "abstention", "error", "done"):
            out[event] = data
    return out


def judge_record(
    ai: WorkersAI, judge_sem: threading.Semaphore, rec: dict[str, Any], row: dict[str, Any]
) -> None:
    """Judge one in-corpus record (shared by local and service runners)."""
    if not rec["in_corpus"]:
        return
    if rec["abstained"] or rec["error"] or not rec["answer"]:
        rec["acceptable"] = False
        rec["judge_reason"] = "no answer delivered (abstained/error)"
        return
    with judge_sem:
        try:
            verdict = judge_answer(
                ai, row["question"], row["reference_answer"], rec["answer"]
            )
        except JudgeError as exc:
            rec["acceptable"] = False
            rec["judge_error"] = str(exc)[:300]
            return
    rec["acceptable"] = verdict["acceptable"]
    rec["judge_reason"] = verdict["reason"]
    usage = verdict["usage"]
    judge_cost = token_cost(JUDGE_MODEL, usage["prompt_tokens"], usage["completion_tokens"])
    rec["cost_usd"] += judge_cost
    rec["cost_parts"]["judge_usage"] = usage
    rec["cost_parts"]["judge_cost_usd"] = judge_cost


class LocalRunner:
    """In-process pipeline with live Workers AI + local SQLite store."""

    def __init__(self, threshold: float, concurrency: int) -> None:
        self.ai = WorkersAI()
        if not self.ai.token:
            raise SystemExit(
                "CF_API_TOKEN / CLOUDFLARE_API_TOKEN missing - cannot run the live eval. "
                "STOP: do not fabricate the report."
            )
        db_path = REPO / "var" / f"eval-{uuid.uuid4().hex[:8]}.db"
        db_path.parent.mkdir(exist_ok=True)
        con = sqlite3.connect(db_path)
        con.executescript((REPO / "deploy" / "migrations" / "0001_init.sql").read_text())
        con.commit()
        con.close()
        self.store = D1Store(local_path=str(db_path))
        self.breakers = Breakers(
            chat=CircuitBreaker("chat"),
            embeddings=CircuitBreaker("embeddings"),
            d1=CircuitBreaker("d1"),
        )
        self.searcher = TimingSearcher(
            HybridSearcher(INDEX_DIR, GuardedEmbedder(self.ai, self.breakers.embeddings))
        )
        self.searcher.inner.preload()
        self.chat_model = os.environ.get("CHAT_MODEL", DEFAULT_CHAT_MODEL)
        self.fallback_model = os.environ.get("CHAT_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL)
        self.pipeline = Pipeline(
            searcher=self.searcher,
            chat=GuardedChat(self.ai, self.breakers.chat),
            store=self.store,
            primary_model=self.chat_model,
            fallback_model=self.fallback_model,
            threshold=threshold,
            breakers=self.breakers,
        )
        self.judge_sem = threading.Semaphore(min(2, concurrency))
        self.agent = "eval"

    def ask(self, row: dict[str, Any]) -> dict[str, Any]:
        question = row["question"]
        sanitized = sanitize(question)
        sid = uuid.uuid4().hex
        self.store.create_session(sid, self.agent)
        ctx = TurnContext(
            session_id=sid,
            agent_id=self.agent,
            seq=1,
            sanitized_question=sanitized,
            retrieval_query=sanitized,
            history=[],
        )
        t0 = time.monotonic()
        raw: list[tuple[float, str]] = []
        error: str | None = None
        try:
            for block in self.pipeline.run(ctx):
                raw.append((time.monotonic(), block))
        except Exception as exc:  # noqa: BLE001 - record the failure honestly
            error = f"pipeline_exception: {exc}"
        ev = parse_sse_events(raw)
        done = ev.get("done") or {}
        total_ms = (raw[-1][0] - t0) * 1000 if raw else 0.0
        result = self.searcher.last_result
        retrieval_ms = self.searcher.last_ms if result is not None else 0.0
        answer = done.get("answer", "")
        citations = [c["url"] for c in done.get("citations") or []]
        abstained = bool(done.get("abstained")) or "abstention" in ev
        rec: dict[str, Any] = {
            "id": row["id"],
            "question": question,
            "topic": row["topic"],
            "in_corpus": row["in_corpus"],
            "expected_citations": row["expected_citations"],
            "answer": answer,
            "citations": citations,
            "abstained": abstained,
            "abstention_reason": (ev.get("abstention") or {}).get("reason"),
            "advisory_present": bool(done.get("advisory")) or ADVISORY in answer,
            "error": error or (ev.get("error") or {}).get("code"),
            "retrieval_ms": round(retrieval_ms, 1),
            "ttft_ms": round(ev["ttft_ms"], 1) if ev["ttft_ms"] is not None else None,
            "total_ms": round(total_ms, 1),
            "trace_id": done.get("trace_id"),
        }
        # Cost: embed query tokens (cl100k approx) + chat input/output (cl100k
        # approx of the exact message construction the pipeline uses).
        embed_tokens = ntokens(sanitized)
        chat_in = 0
        if result is not None and not abstained:
            context = "\n\n".join(
                f"[{c.title}] ({c.article_url})\n{c.text}" for c in result.chunks
            )
            chat_in = ntokens(f"{SYSTEM_PROMPT}\n\nRetrieved context:\n{context}") + ntokens(
                sanitized
            )
        chat_out = ntokens(answer) if answer else 0
        rec["cost_usd"] = token_cost(EMBED_MODEL, embed_tokens, 0) + token_cost(
            self.chat_model, chat_in, chat_out
        )
        rec["cost_parts"] = {
            "embed_tokens_approx": embed_tokens,
            "chat_input_tokens_approx": chat_in,
            "chat_output_tokens_approx": chat_out,
        }
        return rec

    def judge(self, rec: dict[str, Any], row: dict[str, Any]) -> None:
        judge_record(self.ai, self.judge_sem, rec, row)


class ServiceRunner:
    """Against a deployed/local HTTP service (R9.S2 'deployed or local service')."""

    def __init__(self, base_url: str, password: str, concurrency: int) -> None:
        self.base = base_url.rstrip("/")
        self.ai = WorkersAI()
        res = httpx.post(
            f"{self.base}/api/auth/login",
            json={"password": password, "agent_name": "eval"},
            timeout=30,
        )
        if res.status_code != 200:
            raise SystemExit(f"eval login failed: HTTP {res.status_code}")
        self.token = res.json()["token"]
        self.chat_model = os.environ.get("CHAT_MODEL", DEFAULT_CHAT_MODEL)
        self.judge_sem = threading.Semaphore(min(2, concurrency))

    def ask(self, row: dict[str, Any]) -> dict[str, Any]:
        t0 = time.monotonic()
        raw: list[tuple[float, str]] = []
        error: str | None = None
        try:
            with httpx.stream(
                "POST",
                f"{self.base}/api/chat",
                json={"question": row["question"]},
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=120,
            ) as resp:
                if resp.status_code != 200:
                    error = f"http_{resp.status_code}"
                else:
                    buf = ""
                    for chunk in resp.iter_text():
                        buf += chunk
                        while "\n\n" in buf:
                            block, buf = buf.split("\n\n", 1)
                            raw.append((time.monotonic(), block))
        except httpx.HTTPError as exc:
            error = f"transport: {exc}"
        ev = parse_sse_events(raw)
        done = ev.get("done") or {}
        answer = done.get("answer", "")
        sources_ts = next((ts for ts, b in raw if b.startswith("event: sources")), None)
        rec: dict[str, Any] = {
            "id": row["id"],
            "question": row["question"],
            "topic": row["topic"],
            "in_corpus": row["in_corpus"],
            "expected_citations": row["expected_citations"],
            "answer": answer,
            "citations": [c["url"] for c in done.get("citations") or []],
            "abstained": bool(done.get("abstained")) or "abstention" in ev,
            "abstention_reason": (ev.get("abstention") or {}).get("reason"),
            "advisory_present": bool(done.get("advisory")) or ADVISORY in answer,
            "error": error or (ev.get("error") or {}).get("code"),
            # service mode: time-to-sources proxies retrieval (sanitize included)
            "retrieval_ms": round((sources_ts - t0) * 1000, 1) if sources_ts else 0.0,
            "ttft_ms": round(ev["ttft_ms"], 1) if ev["ttft_ms"] is not None else None,
            "total_ms": round((raw[-1][0] - t0) * 1000, 1) if raw else 0.0,
            "trace_id": done.get("trace_id"),
            # server-side context tokens are not visible; question/answer approx only
            "cost_usd": token_cost(
                self.chat_model, ntokens(row["question"]), ntokens(answer) if answer else 0
            ),
            "cost_parts": {"note": "service mode: context tokens not visible"},
        }
        return rec

    def judge(self, rec: dict[str, Any], row: dict[str, Any]) -> None:
        judge_record(self.ai, self.judge_sem, rec, row)


def calibrate(concurrency: int) -> int:
    """Tune the abstention threshold on the labelled calibration split only."""
    rows = load_jsonl(CALIBRATION)
    runner = LocalRunner(threshold=0.0, concurrency=concurrency)

    def measure(row: dict[str, Any]) -> dict[str, Any]:
        result = runner.searcher.inner.search(sanitize(row["question"]), 5)
        return {"id": row["id"], "label": row["label"], "top_cosine": round(result.top_cosine, 4)}

    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        measured = list(pool.map(measure, rows))
    ins = [m["top_cosine"] for m in measured if m["label"] == "in_corpus"]
    outs = [m["top_cosine"] for m in measured if m["label"] == "out_of_corpus"]

    def score(th: float) -> tuple[float, float]:
        tpr = sum(1 for c in ins if c >= th) / len(ins)
        tnr = sum(1 for c in outs if c < th) / len(outs)
        margin = min([abs(c - th) for c in ins + outs] or [0.0])
        return ((tpr + tnr) / 2, margin)

    candidates = sorted({round((a + b) / 2, 4) for a in ins for b in outs} | {0.0, 1.0})
    best = max(candidates, key=score)
    acc, _ = score(best)
    evidence = {
        "method": "midpoint candidates between in/out cosines, max balanced accuracy "
        "(tie: larger margin); calibration split only, never the gold 60",
        "threshold": best,
        "balanced_accuracy": round(acc, 4),
        "in_cosine_min": min(ins),
        "in_cosine_max": max(ins),
        "out_cosine_min": min(outs),
        "out_cosine_max": max(outs),
        "rows": measured,
        "timestamp": datetime.now(UTC).isoformat(),
    }
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "calibration.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(json.dumps({k: v for k, v in evidence.items() if k != "rows"}, indent=2))
    return 0


def run_eval(args: argparse.Namespace) -> int:
    rows = load_jsonl(GOLD)
    if args.limit:
        rows = rows[: args.limit]
    threshold = (
        args.threshold
        if args.threshold is not None
        else float(os.environ.get("ABSTENTION_THRESHOLD", str(DEFAULT_THRESHOLD)))
    )
    if args.base_url:
        password = args.password or os.environ.get("DEMO_PASSWORD", "")
        runner: LocalRunner | ServiceRunner = ServiceRunner(
            args.base_url, password, args.concurrency
        )
        mode = "service"
    else:
        runner = LocalRunner(threshold, args.concurrency)
        mode = "local"

    def process(row: dict[str, Any]) -> dict[str, Any]:
        rec = runner.ask(row)
        runner.judge(rec, row)
        print(
            f"[{rec['id']}] abstained={rec['abstained']} "
            f"acceptable={rec.get('acceptable', '-')} total_ms={rec['total_ms']}",
            file=sys.stderr,
            flush=True,
        )
        return rec

    t0 = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        results = list(pool.map(process, rows))
    wall_s = round(time.monotonic() - t0, 1)

    metrics = compute_metrics(results)
    chat_model = os.environ.get("CHAT_MODEL", DEFAULT_CHAT_MODEL)
    report: dict[str, Any] = {
        "judge": JUDGE_MODEL,
        "rubric_pinned": True,
        "rubric_version": RUBRIC_VERSION,
        "chat_model": chat_model,
        "chat_fallback_model": os.environ.get("CHAT_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL),
        "mode": mode,
        "threshold": threshold,
        "timestamp": datetime.now(UTC).isoformat(),
        "wall_seconds": wall_s,
        "questions": len(results),
        **metrics,
        "notes": [
            "judge tokens = real API usage; chat/embed tokens = cl100k approximation "
            "(model tokenizers not exposed on the streaming wire)",
            "free-plan chat models priced $0 within allocation (D015/D019); "
            "gpt-oss-120b at Cloudflare list price $0.35/$0.75 per M",
            "latency measured locally in-process (deployed NFR locks at CP5)",
        ],
    }
    if chat_model == QUALITY_SWITCH_MODEL:
        report["switched_via"] = "env"
        report["rerun"] = True
    if SPOT_CHECK.exists():
        items = json.loads(SPOT_CHECK.read_text())
        report["human_spot_check"] = {
            "questions": len(items),
            "method": "implementer manual review of recorded answers (outside the exit code)",
            "items": items,
        }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n")
    details = Path(args.details)
    details.parent.mkdir(parents=True, exist_ok=True)
    details.write_text("".join(json.dumps(r) + "\n" for r in results))
    summary = {k: report[k] for k in (
        "acceptable_rate", "citation_precision", "abstention_correct",
        "advisory_coverage", "retrieval_p95_ms", "ttft_p95_ms", "total_p95_ms",
        "cost_usd", "gates", "exit_code",
    )}
    print(json.dumps(summary, indent=2))
    return int(metrics["exit_code"])


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="eval.run",
        description="Run the 60-question gold eval with the fixed glm-5.3 judge "
        "(R9). Exit 0 iff the quality gates hold.",
    )
    parser.add_argument("--local", action="store_true", help="in-process pipeline + live Workers AI")
    parser.add_argument("--base-url", help="run against a deployed/local HTTP service instead")
    parser.add_argument("--password", help="service login password (default: DEMO_PASSWORD env)")
    parser.add_argument("--calibrate", action="store_true",
                        help="tune the abstention threshold on the calibration split and exit")
    parser.add_argument("--threshold", type=float, help="override the abstention cosine threshold")
    parser.add_argument("--concurrency", type=int, default=4, help="parallel questions (default 4)")
    parser.add_argument("--limit", type=int, help="run only the first N questions (debug)")
    parser.add_argument("--out", default=str(EVIDENCE / "eval-report.json"),
                        help="report path (default docs/evidence/eval-report.json)")
    parser.add_argument("--details", default=str(EVIDENCE / "eval-details.jsonl"),
                        help="per-question details path")
    args = parser.parse_args()
    if args.calibrate:
        return calibrate(args.concurrency)
    if not args.local and not args.base_url:
        parser.error("choose --local (in-process) or --base-url (HTTP service)")
    return run_eval(args)


if __name__ == "__main__":
    raise SystemExit(main())