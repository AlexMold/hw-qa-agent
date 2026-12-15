"""HTTP API layer (stub)."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from taxdome_qa.api.auth import (
    Unauthorized,
    check_login_rate,
    issue_token,
    password_ok,
    require_agent,
    validate_auth_config,
)
from taxdome_qa.store.d1 import D1Store

router = APIRouter()


class ErrorResponse(BaseModel):
    detail: str


class ErrorBody(BaseModel):
    error: str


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
    question: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    session_id: str
    turn_id: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    abstained: bool = False
    reason: str | None = None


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
    response_model=ChatResponse,
    responses={401: {"model": ErrorBody}, 501: {"model": ErrorResponse}},
    dependencies=[Depends(require_agent)],
)
def chat(body: ChatRequest) -> ChatResponse:
    raise HTTPException(status_code=501, detail="not implemented")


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
    store: D1Store = request.app.state.store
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
