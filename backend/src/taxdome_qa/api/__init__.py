"""HTTP API layer: auth, chat SSE pipeline, agent-scoped sessions."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import AsyncIterator
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import iterate_in_threadpool, run_in_threadpool

from taxdome_qa.api.auth import (
    Unauthorized,
    check_login_rate,
    issue_token,
    password_ok,
    require_agent,
    validate_auth_config,
)
from taxdome_qa.api.limits import TokenBucket
from taxdome_qa.api.spend import CAP_MICRO_USD, SpendGuard
from taxdome_qa.ports import TurnStore
from taxdome_qa.rag.pipeline import Pipeline, TurnContext, build_history
from taxdome_qa.rag.sanitize import sanitize

router = APIRouter()


class ErrorResponse(BaseModel):
    detail: str


class ErrorBody(BaseModel):
    error: str


class BudgetBody(BaseModel):
    error: str
    message: str


class HealthResponse(BaseModel):
    status: str


class LoginRequest(BaseModel):
    password: str | None = None
    agent_name: str | None = Field(default=None, max_length=100)


class LoginResponse(BaseModel):
    token: str
    expires_at: datetime


class Citation(BaseModel):
    url: str
    title: str


class ChatRequest(BaseModel):
    session_id: str | None = None
    # Bounds enforced in the handler so the 422 body carries the distinct
    # invalid_question code (R4.S3); extra fields (e.g. agent_id) are ignored (I1).
    question: str


class ChatResponse(BaseModel):
    session_id: str
    turn_id: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    abstained: bool = False
    reason: str | None = None
    advisory: str | None = None
    trace_id: str | None = None
    cost: int | None = None


class Turn(BaseModel):
    id: str
    seq: int
    question_sanitized: str
    answer: str
    created_at: datetime


class SessionResponse(BaseModel):
    id: str
    agent_id: str
    created_at: datetime
    last_active_at: datetime
    turn_count: int
    turns: list[Turn] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    trace_id: str
    session_id: str
    rating: int | None = Field(default=None, ge=1, le=5)
    comment: str | None = None


class FeedbackResponse(BaseModel):
    id: str
    created_at: datetime


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post(
    "/api/auth/login",
    response_model=LoginResponse,
    responses={401: {"model": ErrorBody}, 429: {"model": ErrorBody}},
)
def login(body: LoginRequest, request: Request) -> LoginResponse:
    ip = request.client.host if request.client else "unknown"
    check_login_rate(request.app.state, ip)
    if not password_ok(body.password) or not body.agent_name:
        raise Unauthorized()
    token, expires_at = issue_token(body.agent_name, validate_auth_config())
    return LoginResponse(token=token, expires_at=expires_at)


@router.post(
    "/api/chat",
    responses={
        200: {
            "description": "SSE stream: sources/token/abstention/error/done. "
            "The done event carries the ChatResponse payload.",
            "model": ChatResponse,
            "content": {"text/event-stream": {}},
        },
        401: {"model": ErrorBody},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        422: {"model": ErrorBody},
        429: {"model": ErrorBody},
        503: {"model": BudgetBody},
    },
)
async def chat(
    body: ChatRequest, request: Request, agent_id: str = Depends(require_agent)
) -> Response:
    """Caps -> distinct 422 codes; agent scope comes only from the verified JWT (I1).

    R6.S1: token bucket (2 rps, burst 20) + in-flight semaphore(20) -> 429 +
    Retry-After. The semaphore is held for the whole SSE stream. Blocking store
    work runs in the threadpool so the event loop stays responsive.
    """
    question = body.question
    if not question.strip() or len(question) > 2000:
        return JSONResponse(status_code=422, content={"error": "invalid_question"})
    state = request.app.state
    bucket: TokenBucket = state.bucket
    if not bucket.try_acquire():
        return JSONResponse(
            status_code=429,
            content={"error": "rate_limited"},
            headers={"Retry-After": str(bucket.retry_after())},
        )
    sem: asyncio.Semaphore = state.semaphore
    # Single event loop: no await between locked() and acquire() -> no race.
    if sem.locked():
        return JSONResponse(
            status_code=429, content={"error": "rate_limited"}, headers={"Retry-After": "1"}
        )
    await sem.acquire()
    stream_owned = False
    try:
        spend: SpendGuard = state.spend
        if await run_in_threadpool(spend.check) >= CAP_MICRO_USD:  # R12.S3 hard cap
            return JSONResponse(
                status_code=503,
                content={
                    "error": "budget_exceeded",
                    "message": "Monthly budget cap reached; new requests pause until next month.",
                },
            )
        store: TurnStore = state.store
        prep = await run_in_threadpool(_prepare, store, body.session_id, agent_id, question)
        if isinstance(prep, JSONResponse):
            return prep
        pipeline: Pipeline = state.pipeline
        stream_owned = True  # the stream wrapper releases the semaphore when it ends
        return StreamingResponse(
            _guarded_stream(pipeline, prep, sem), media_type="text/event-stream"
        )
    finally:
        if not stream_owned:
            sem.release()


async def _guarded_stream(
    pipeline: Pipeline, ctx: TurnContext, sem: asyncio.Semaphore
) -> AsyncIterator[str]:
    """Iterate the sync pipeline in the threadpool; release the in-flight slot."""
    try:
        async for event in iterate_in_threadpool(pipeline.run(ctx)):
            yield event
    finally:
        sem.release()


def _prepare(
    store: TurnStore, session_id: str | None, agent_id: str, question: str
) -> TurnContext | JSONResponse:
    """Session caps + history window; agent scope only from the verified JWT (I1).

    D1 failure (or its breaker OPEN) degrades to a best-effort context: the
    answer is still delivered and turn/trace writes stay best-effort (R12.S1).
    """
    sanitized = sanitize(question)
    sid = session_id or uuid.uuid4().hex
    try:
        if session_id:
            status = store.admit_turn(session_id, agent_id)
            if status != "ok":
                code = {"forbidden": 403, "not_found": 404}.get(status, 422)
                return JSONResponse(status_code=code, content={"error": status})
        else:
            store.create_session(sid, agent_id)
            store.admit_turn(sid, agent_id)
        sess = store.get_session(sid)
        if sess is None:  # pragma: no cover - just admitted above
            return JSONResponse(status_code=404, content={"detail": "session_not_found"})
        turns = store.get_turns(sid)
        prev = str(turns[-1]["question_sanitized"]) if turns else ""
        return TurnContext(
            session_id=sid,
            agent_id=agent_id,
            seq=int(sess["turn_count"]),
            sanitized_question=sanitized,
            retrieval_query=f"{sanitized} {prev}" if prev else sanitized,
            history=build_history(turns),
        )
    except Exception:  # noqa: BLE001 - D1 down/breaker OPEN -> best-effort degraded context
        return TurnContext(
            session_id=sid,
            agent_id=agent_id,
            seq=1,
            sanitized_question=sanitized,
            retrieval_query=sanitized,
            history=[],
        )


@router.get(
    "/api/sessions/{session_id}",
    response_model=SessionResponse,
    responses={
        401: {"model": ErrorBody},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def get_session(
    session_id: str, request: Request, agent_id: str = Depends(require_agent)
) -> SessionResponse:
    """Agent-scoped reload (R4.S1, invariant I5): cross-agent read -> 403."""
    store: TurnStore = request.app.state.store
    sess = store.get_session(session_id)
    if sess is None:
        raise HTTPException(status_code=404, detail="session_not_found")
    if sess["agent_id"] != agent_id:
        raise HTTPException(status_code=403, detail="forbidden")
    turns = [
        Turn(
            id=t["id"],
            seq=t["seq"],
            question_sanitized=t["question_sanitized"],
            answer=t["answer"],
            created_at=t["created_at"],
        )
        for t in store.get_turns(session_id)
    ]
    return SessionResponse(
        id=sess["id"],
        agent_id=sess["agent_id"],
        created_at=sess["created_at"],
        last_active_at=sess["last_active_at"],
        turn_count=sess["turn_count"],
        turns=turns,
    )


@router.post(
    "/api/feedback",
    response_model=FeedbackResponse,
    responses={401: {"model": ErrorBody}, 501: {"model": ErrorResponse}},
    dependencies=[Depends(require_agent)],
)
def feedback(body: FeedbackRequest) -> FeedbackResponse:
    raise HTTPException(status_code=501, detail="not implemented")
