"""HTTP API layer (stub)."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter()


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str


class LoginRequest(BaseModel):
    password: str
    agent_name: str = Field(min_length=1, max_length=100)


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
    responses={501: {"model": ErrorResponse}},
)
def login(body: LoginRequest) -> LoginResponse:
    raise HTTPException(status_code=501, detail="not implemented")


@router.post(
    "/api/chat",
    response_model=ChatResponse,
    responses={501: {"model": ErrorResponse}},
)
def chat(body: ChatRequest) -> ChatResponse:
    raise HTTPException(status_code=501, detail="not implemented")


@router.get(
    "/api/sessions/{session_id}",
    response_model=SessionResponse,
    responses={501: {"model": ErrorResponse}},
)
def get_session(session_id: str) -> SessionResponse:
    raise HTTPException(status_code=501, detail="not implemented")


@router.post(
    "/api/feedback",
    response_model=FeedbackResponse,
    responses={501: {"model": ErrorResponse}},
)
def feedback(body: FeedbackRequest) -> FeedbackResponse:
    raise HTTPException(status_code=501, detail="not implemented")
