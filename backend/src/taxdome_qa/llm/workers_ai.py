"""Workers AI REST adapters (task 6, D015): bge-m3 Embedder + streaming ChatModel.

Production endpoint: {base}/accounts/{CF_ACCOUNT_ID}/ai/run/{model}. The token
comes from the environment only: WORKERS_AI_API_TOKEN (test seam) else
CF_API_TOKEN / CLOUDFLARE_API_TOKEN (Workers-AI-scoped child token). The locked
suite mocks THIS HTTP boundary (tests/harness.py MockWorkersAI); nothing else.

A stream that ends without the [DONE] sentinel is a mid-stream failure (R5.S6):
it raises AFTER tokens were yielded, so the pipeline must not fall back.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterator, Sequence
from typing import Any

import httpx

DEFAULT_BASE = "https://api.cloudflare.com/client/v4"
EMBED_MODEL = "@cf/baai/bge-m3"
DEFAULT_CHAT_MODEL = "@cf/google/gemma-4-26b-a4b-it"
DEFAULT_FALLBACK_MODEL = "@cf/zai-org/glm-4.7-flash"


class WorkersAIError(RuntimeError):
    """Upstream failure (5xx / capacity / incomplete stream) -> R5.S6 handling."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class WorkersAI:
    """Implements ports.Embedder and ports.ChatModel against Workers AI REST."""

    def __init__(
        self,
        base_url: str | None = None,
        account_id: str | None = None,
        token: str | None = None,
        timeout: float = 60.0,
        embed_model: str | None = None,
    ) -> None:
        self.base = (base_url or os.environ.get("WORKERS_AI_BASE_URL") or DEFAULT_BASE).rstrip("/")
        self.account = (
            account_id
            or os.environ.get("CF_ACCOUNT_ID")
            or os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
        )
        self.token = (
            token
            or os.environ.get("WORKERS_AI_API_TOKEN")
            or os.environ.get("CF_API_TOKEN")
            or os.environ.get("CLOUDFLARE_API_TOKEN", "")
        )
        self.timeout = timeout
        self.embed_model = embed_model or os.environ.get("EMBEDDING_MODEL", EMBED_MODEL)

    def _url(self, model: str) -> str:
        return f"{self.base}/accounts/{self.account}/ai/run/{model}"

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        """bge-m3 (1024d). POST {text:[...]} -> result.data."""
        if not texts:
            return []
        resp = httpx.post(
            self._url(self.embed_model),
            json={"text": list(texts)},
            headers=self._headers(),
            timeout=self.timeout,
        )
        if resp.status_code != 200:
            raise WorkersAIError(f"embed HTTP {resp.status_code}", status=resp.status_code)
        body = resp.json()
        if not body.get("success"):
            raise WorkersAIError(f"embed failed: {str(body.get('errors'))[:200]}")
        return [list(map(float, v)) for v in body["result"]["data"]]

    def complete(
        self, messages: Sequence[dict[str, str]], model: str, max_tokens: int = 4096
    ) -> dict[str, Any]:
        """Non-streaming completion (eval judge, R9.S2). Returns the raw result
        object (OpenAI-compatible: choices/usage, or legacy response)."""
        resp = httpx.post(
            self._url(model),
            # reasoning_effort low: the judge's reasoning must fit the token budget
            # (a full-effort run can spend it all on reasoning and return no content).
            json={
                "messages": list(messages),
                "max_tokens": max_tokens,
                "reasoning_effort": "low",
            },
            headers=self._headers(),
            timeout=self.timeout,
        )
        if resp.status_code != 200:
            raise WorkersAIError(f"complete HTTP {resp.status_code}", status=resp.status_code)
        body = resp.json()
        if not body.get("success", True) and "result" not in body:
            raise WorkersAIError(f"complete failed: {str(body.get('errors'))[:200]}")
        result: dict[str, Any] = body.get("result", body)
        return result

    def stream(
        self, messages: Sequence[dict[str, str]], model: str, max_tokens: int = 600
    ) -> Iterator[str]:
        """Streaming chat. Yields response pieces; raises on HTTP error or no [DONE]."""
        saw_done = False
        # Reasoning models (gemma-4/glm-4.7/gpt-oss) spend output tokens on hidden
        # reasoning first; with the locked <=600 request cap that can leave ZERO
        # visible content. Disable thinking where the template supports it and
        # keep gpt-oss reasoning minimal (live-probed 2026-12-15). The delivered
        # answer is still hard-capped at 600 cl100k tokens by the pipeline.
        extra = {
            "chat_template_kwargs": {"enable_thinking": False},
            "reasoning_effort": "low",
        }
        with httpx.stream(
            "POST",
            self._url(model),
            json={
                "messages": list(messages),
                "max_tokens": max_tokens,
                "stream": True,
                **extra,
            },
            headers=self._headers(),
            timeout=self.timeout,
        ) as resp:
            if resp.status_code != 200:
                raise WorkersAIError(f"chat HTTP {resp.status_code}", status=resp.status_code)
            for line in resp.iter_lines():
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    saw_done = True
                    break
                try:
                    obj = json.loads(payload)
                except ValueError:
                    continue
                # Two wire formats: legacy/mock {"response": "..."} and the
                # OpenAI-compatible chunks real models emit (choices[].delta.content).
                piece = obj.get("response")
                if not piece:
                    choices = obj.get("choices") or []
                    if choices:
                        piece = (choices[0].get("delta") or {}).get("content")
                if piece:
                    yield piece
        if not saw_done:
            raise WorkersAIError("chat stream ended without [DONE]")
