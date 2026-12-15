"""Shared locked-suite harness: mock Workers AI boundary, real SQLite store seam, helpers.

Coined test contracts (the Implementer must satisfy these; documented in
changes/build-support-qa-mvp/reviews/test-author-stop-1.md):

Env seams
- D1_LOCAL_PATH: when set, the store adapter uses this local SQLite file
  (schema = deploy/migrations/0001_init.sql) instead of Cloudflare D1 REST.
- WORKERS_AI_BASE_URL: Workers AI REST root. The adapter POSTs
  {base}/accounts/{CF_ACCOUNT_ID}/ai/run/{model}. Tests point it at the mock below.
- DEMO_PASSWORD: the shared login password (D009/D014).
- JWT_SECRET, CHAT_MODEL, CHAT_FALLBACK_MODEL: per D014/D015.
- BREAKER_COOLDOWN_SECONDS: circuit-breaker cooldown override (default 30) so
  half-open recovery is testable inside the 60 s suite bound.

Artifacts
- Rebuild output: corpus/index/{fts5.db,vectors.npy,manifest.json}.
- Committed ground truth: corpus/manifest.json
  {chunk_count, page_count, chunks:[{chunk_id, article_url, sha256, title, category, locale, audience}]}.
- Evidence (committed): docs/evidence/*.json - schemas asserted in tests/cli/.

Protocols
- SSE events (spec R5): sources {"urls":[...]}, token {"text":"..."},
  abstention {"reason":"..."}, error {"message":"..."},
  done {"session_id","turn_id","answer","citations":[{"url","title"}],"abstained"}.
- Workers AI mock: chat streams `data: {"response":"<token>"}`; embeddings reply
  {"success":true,"result":{"data":[[floats]]}}; chat request carries messages/max_tokens.

Only the external Workers AI HTTP boundary is mocked. The store is a REAL SQLite
database created from the committed D1 schema; failure injection uses real SQL
triggers / file permissions, never implementation hooks.
"""

from __future__ import annotations

import array
import ast
import base64
import hashlib
import hmac
import json
import os
import sqlite3
import struct
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
VENV_PY = REPO / "backend" / ".venv" / "bin" / "python"
SCHEMA = REPO / "deploy" / "migrations" / "0001_init.sql"
INDEX_DIR = REPO / "corpus" / "index"
GOLD_MANIFEST = REPO / "corpus" / "manifest.json"
EVIDENCE = REPO / "docs" / "evidence"

TEST_JWT_SECRET = "locked-suite-test-secret-0123456789abcdef"  # 40 chars, >= 32 (D014)
TEST_PASSWORD = "test-password-123"
CHAT_MODEL = "@cf/google/gemma-4-26b-a4b-it"
FALLBACK_MODEL = "@cf/zai-org/glm-4.7-flash"


# --------------------------------------------------------------------------- db
def make_db(path: Path) -> Path:
    """Create a REAL test database from the committed D1 schema."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(path)
    con.executescript(SCHEMA.read_text())
    con.commit()
    con.close()
    return path


def db_connect(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    return con


def seed_session(
    db: Path,
    session_id: str,
    agent_id: str = "ann",
    turn_count: int = 0,
    idle_days: float = 0.0,
    long_answers: bool = False,
) -> None:
    """Insert a session (+ turns) directly into the real test DB."""
    con = db_connect(db)
    con.execute(
        "INSERT INTO sessions (id, agent_id, created_at, last_active_at, turn_count) "
        "VALUES (?, ?, datetime('now', ?), datetime('now', ?), ?)",
        (session_id, agent_id, f"-{idle_days} days", f"-{idle_days} days", turn_count),
    )
    long_answer = ("word " * 500).strip()  # ~650 cl100k tokens, forces the 1500 cap
    for i in range(turn_count):
        con.execute(
            "INSERT INTO turns (id, session_id, seq, question_sanitized, answer, created_at) "
            "VALUES (?, ?, ?, ?, ?, datetime('now'))",
            (
                f"{session_id}-t{i}",
                session_id,
                i + 1,
                f"seeded question {i}",
                long_answer if long_answers else f"seeded answer {i}",
            ),
        )
    con.commit()
    con.close()


def seed_spend(db: Path, micro_usd: int) -> None:
    """Month-to-date spend rows in query_events (cost INTEGER micro-USD, D024)."""
    con = db_connect(db)
    con.execute(
        "INSERT INTO query_events (id, question_hash, cost, latency_ms, created_at) "
        "VALUES ('spend-seed', 'h', ?, 10, datetime('now'))",
        (micro_usd,),
    )
    con.commit()
    con.close()


# -------------------------------------------------------------------------- npy
def read_npy(path: Path) -> tuple[tuple[int, ...], array.array]:
    """Minimal stdlib .npy reader (float32, little-endian, C order)."""
    raw = path.read_bytes()
    assert raw[:6] == b"\x93NUMPY", "not an npy file"
    if raw[6] == 1:
        hlen = struct.unpack("<H", raw[8:10])[0]
        off = 10
    else:
        hlen = struct.unpack("<I", raw[8:12])[0]
        off = 12
    header = ast.literal_eval(raw[off : off + hlen].decode("latin1"))
    assert header["descr"] in ("<f4", "|f4"), header["descr"]
    data = array.array("f")
    data.frombytes(raw[off + hlen :])
    return tuple(header["shape"]), data


def index_vectors() -> tuple[list[float], int]:
    """First chunk vector + chunk count from the rebuilt index."""
    shape, data = read_npy(INDEX_DIR / "vectors.npy")
    dim = shape[1]
    return list(data[:dim]), shape[0]


def index_manifest() -> dict[str, Any]:
    return json.loads((INDEX_DIR / "manifest.json").read_text())


def chunk0_url() -> str:
    try:
        return index_manifest()["chunks"][0]["article_url"]
    except (OSError, KeyError, IndexError, AssertionError):
        # Pre-implementation (RED): the index does not exist yet. Tests must fail
        # on the missing HTTP behavior, not on a fixture file read.
        return "https://help.taxdome.com/en/articles/placeholder"


# -------------------------------------------------------------------------- jwt
def b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def b64url_decode(seg: str) -> bytes:
    return base64.urlsafe_b64decode(seg + "=" * (-len(seg) % 4))


def jwt_parts(token: str) -> tuple[dict, dict, str]:
    h, p, s = token.split(".")
    return json.loads(b64url_decode(h)), json.loads(b64url_decode(p)), s


def jwt_sign(payload: dict, secret: str, header: dict | None = None) -> str:
    hdr = header or {"alg": "HS256", "typ": "JWT"}
    seg = b64url(json.dumps(hdr, separators=(",", ":")).encode()) + "." + b64url(
        json.dumps(payload, separators=(",", ":")).encode()
    )
    sig = hmac.new(secret.encode(), seg.encode(), hashlib.sha256).digest()
    return seg + "." + b64url(sig)


def jwt_signature_ok(token: str, secret: str) -> bool:
    seg, sig = token.rsplit(".", 1)
    want = hmac.new(secret.encode(), seg.encode(), hashlib.sha256).digest()
    return hmac.compare_digest(b64url(want), sig)


# -------------------------------------------------------------------------- sse
def parse_sse(body: str) -> list[tuple[str, Any]]:
    events: list[tuple[str, Any]] = []
    for block in body.split("\n\n"):
        event, data = "message", None
        for line in block.splitlines():
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                raw = line[5:].strip()
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    data = raw
        if data is not None:
            events.append((event, data))
    return events


def event_names(events: list[tuple[str, Any]]) -> list[str]:
    return [e for e, _ in events]


# ------------------------------------------------------------- mock Workers AI
class MockWorkersAI:
    """Real local HTTP server standing in for the Workers AI REST boundary.

    Records every call (model + body) so tests can assert fallback order,
    history windows, sanitized egress and breaker fail-fast.
    """

    def __init__(self) -> None:
        self.chat_calls: list[dict] = []
        self.embed_calls: list[dict] = []
        self.chat_script: list[Any] = []  # per-call behaviors, consumed in order
        self.default_chat: Any = "ok"
        self.embed_mode = "chunk0"  # chunk0 | orthogonal | fail500 | fail429
        self.server: ThreadingHTTPServer | None = None
        self.port = 0
        self._lock = threading.Lock()

    # -- lifecycle
    def start(self, port: int = 0) -> "MockWorkersAI":
        mock = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a: Any) -> None:  # silence
                pass

            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                model = self.path.split("/ai/run/")[-1]
                if "bge-m3" in model:
                    mock._embed(self, body)
                else:
                    mock._chat(self, model, body)

        self.server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def stop(self) -> None:
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    # -- behavior
    def _next_chat(self) -> Any:
        with self._lock:
            if self.chat_script:
                return self.chat_script.pop(0)
            return self.default_chat

    def _embed(self, h: BaseHTTPRequestHandler, body: dict) -> None:
        with self._lock:
            self.embed_calls.append({"body": body})
        mode = self.embed_mode
        if mode in ("fail500", "fail429"):
            h.send_error(500 if mode == "fail500" else 429)
            return
        if mode == "chunk0":
            vec, _ = index_vectors()
        else:  # orthogonal: one-hot at the smallest component -> cosine ~ 0
            vec, _ = index_vectors()
            k = min(range(len(vec)), key=lambda i: abs(vec[i]))
            vec = [1.0 if i == k else 0.0 for i in range(len(vec))]
        texts = body.get("text") or body.get("texts") or [""]
        payload = json.dumps({"success": True, "result": {"data": [vec for _ in texts]}})
        h.send_response(200)
        h.send_header("Content-Type", "application/json")
        h.send_header("Content-Length", str(len(payload)))
        h.end_headers()
        h.wfile.write(payload.encode())

    def _answer_text(self) -> str:
        try:
            url = chunk0_url()
        except (OSError, KeyError, IndexError, AssertionError):
            url = "https://help.taxdome.com/en/articles/placeholder"
        return (
            "1. Open the Settings page.\n2. Select the Security tab.\n"
            f"3. Save your changes.\nSource: {url}"
        )

    def _chat(self, h: BaseHTTPRequestHandler, model: str, body: dict) -> None:
        with self._lock:
            self.chat_calls.append({"model": model, "body": body})
        behavior = self._next_chat()
        if isinstance(behavior, str):
            behavior = {"type": behavior}
        kind = behavior.get("type", "ok")
        if kind in ("fail500", "fail429"):
            h.send_error(500 if kind == "fail500" else 429)
            return
        answer = behavior.get("answer") or self._answer_text()
        delay = float(behavior.get("delay", 0.0))
        h.send_response(200)
        h.send_header("Content-Type", "text/event-stream")
        h.end_headers()
        words = answer.split(" ")
        chunks = [" ".join(words[i : i + 4]) + " " for i in range(0, len(words), 4)]
        sent = 0
        for piece in chunks:
            if kind == "drop_after_2" and sent >= 2:
                break  # abrupt connection end mid-stream
            h.wfile.write(f"data: {json.dumps({'response': piece})}\n\n".encode())
            h.wfile.flush()
            sent += 1
            if delay:
                import time

                time.sleep(delay)
        if kind != "drop_after_2":
            h.wfile.write(b"data: [DONE]\n\n")
            h.wfile.flush()
        self.close_connection = True


# ----------------------------------------------------------------- http helpers
def bearer(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def do_login(client: Any, agent: str = "ann") -> str:
    res = client.post(
        "/api/auth/login", json={"password": TEST_PASSWORD, "agent_name": agent}
    )
    assert res.status_code == 200, f"login missing behavior: {res.status_code} {res.text[:200]}"
    return res.json()["token"]


def ask(client: Any, token: str, question: str, session_id: str | None = None) -> tuple:
    """POST /api/chat and parse the SSE stream. Asserts 200 first (RED on the 501 stub)."""
    payload: dict = {"question": question}
    if session_id:
        payload["session_id"] = session_id
    res = client.post("/api/chat", json=payload, headers=bearer(token))
    assert res.status_code == 200, f"chat missing behavior: {res.status_code} {res.text[:200]}"
    return res, parse_sse(res.text)


# ------------------------------------------------------------------- serve mode
def serve() -> None:
    """One app lifecycle for Playwright: mock Workers AI (8901) + uvicorn (8000)."""
    import uvicorn

    var = REPO / "var"
    var.mkdir(exist_ok=True)
    db = make_db(var / "ui-test.db")
    mock = MockWorkersAI().start(8901)
    os.environ.update(
        JWT_SECRET=TEST_JWT_SECRET,
        DEMO_PASSWORD=TEST_PASSWORD,
        CHAT_MODEL=CHAT_MODEL,
        CHAT_FALLBACK_MODEL=FALLBACK_MODEL,
        WORKERS_AI_BASE_URL=mock.url,
        WORKERS_AI_API_TOKEN="test-token",
        CF_ACCOUNT_ID="test-account",
        D1_LOCAL_PATH=str(db),
        BREAKER_COOLDOWN_SECONDS="1",
    )
    print(f"harness: mock Workers AI on {mock.url}, store {db}", flush=True)
    uvicorn.run("taxdome_qa.main:app", host="127.0.0.1", port=8000, log_level="warning")


if __name__ == "__main__":
    import sys

    if "--serve" in sys.argv:
        serve()
    else:
        raise SystemExit("usage: python tests/harness.py --serve")
