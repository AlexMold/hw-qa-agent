"""Real Workers AI REST adapter (bge-m3 embeddings + chat).

The locked suite mocks this HTTP boundary (tests/harness.py MockWorkersAI); snapshot
rebuild with a complete committed cache never calls it. Cache misses (changed/new
chunks) and live production use the real REST endpoint.
"""

from __future__ import annotations

import os
from collections.abc import Iterator, Sequence

import httpx

DEFAULT_BASE = "https://api.cloudflare.com/client/v4"
EMBED_MODEL = "@cf/baai/bge-m3"


class WorkersAIError(RuntimeError):
    pass


class WorkersAIClient:
    def __init__(
        self,
        base_url: str | None = None,
        account_id: str | None = None,
        token: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        self.base = (base_url or os.environ.get("WORKERS_AI_BASE_URL") or DEFAULT_BASE).rstrip("/")
        self.account = account_id or os.environ.get("CF_ACCOUNT_ID", "")
        self.token = token or os.environ.get("WORKERS_AI_API_TOKEN") or os.environ.get("CF_API_TOKEN", "")
        self.timeout = timeout

    def _url(self, model: str) -> str:
        return f"{self.base}/accounts/{self.account}/ai/run/{model}"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}

    def embed(self, texts: Sequence[str], model: str = EMBED_MODEL) -> list[list[float]]:
        """bge-m3 embeddings (1024d). POST {text:[...]} -> result.data."""
        if not texts:
            return []
        resp = httpx.post(
            self._url(model),
            json={"text": list(texts)},
            headers=self._headers(),
            timeout=self.timeout,
        )
        if resp.status_code != 200:
            raise WorkersAIError(f"embed HTTP {resp.status_code}: {resp.text[:200]}")
        data = resp.json()
        if not data.get("success"):
            raise WorkersAIError(f"embed failed: {str(data.get('errors'))[:200]}")
        return [list(map(float, v)) for v in data["result"]["data"]]

    def chat_stream(
        self,
        messages: Sequence[dict[str, str]],
        model: str,
        max_tokens: int = 600,
    ) -> Iterator[str]:
        """Streaming chat completion. Yields response tokens (SSE data: {response})."""
        with httpx.stream(
            "POST",
            self._url(model),
            json={"messages": list(messages), "max_tokens": max_tokens, "stream": True},
            headers=self._headers(),
            timeout=self.timeout,
        ) as resp:
            if resp.status_code != 200:
                raise WorkersAIError(f"chat HTTP {resp.status_code}")
            for line in resp.iter_lines():
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    return
                import json

                try:
                    obj = json.loads(payload)
                except ValueError:
                    continue
                token = obj.get("response")
                if token:
                    yield token
