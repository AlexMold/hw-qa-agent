"""Feedback route (task 11, R7.S2): thumbs-down + comment, sanitized before storage.

POST /api/feedback {trace_id, thumbs_down, comment}. The comment is sanitized
with the task-4 PII sanitizer BEFORE storage and logging; the row links the
trace and its session. Owner-scoped like session reads (I5 spirit): feedback
on another agent's trace -> 403; unknown trace -> 404.

C12 reconciliation (docs/known-debt.md): the scaffold's rating (1-5) field had
no schema column and is removed from the contract. thumbs_down is accepted and
recorded in the structured stdout feedback line; the 0001 feedback table (owned
by the scaffold) has no thumbs_down column - persisting it needs a 0002
migration, deferred to the deploy task (named cut in known-debt).
"""

from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from taxdome_qa.api.auth import require_agent
from taxdome_qa.ports import FeedbackStore, TraceStore
from taxdome_qa.rag.sanitize import sanitize

router = APIRouter()


class FeedbackRequest(BaseModel):
    trace_id: str
    thumbs_down: bool = False
    comment: str | None = Field(default=None, max_length=2000)


class FeedbackResponse(BaseModel):
    id: str
    created_at: datetime


class ErrorBody(BaseModel):
    error: str


class ErrorResponse(BaseModel):
    detail: str


@router.post(
    "/api/feedback",
    response_model=FeedbackResponse,
    status_code=201,
    responses={
        401: {"model": ErrorBody},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def feedback(
    body: FeedbackRequest, request: Request, agent_id: str = Depends(require_agent)
) -> FeedbackResponse:
    store: TraceStore = request.app.state.store
    trace = store.get_trace(body.trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="trace_not_found")
    if trace["agent_id"] != agent_id:
        raise HTTPException(status_code=403, detail="forbidden")
    comment_sanitized = sanitize(body.comment) if body.comment else None
    fid = uuid.uuid4().hex
    feedbacks: FeedbackStore = request.app.state.store
    feedbacks.add_feedback(
        {
            "id": fid,
            "trace_id": body.trace_id,
            "session_id": trace["session_id"],
            "comment_sanitized": comment_sanitized,
        }
    )
    created_at = datetime.now(UTC)
    # Structured stdout line: sanitized comment only, never the raw text (I2).
    print(
        json.dumps(
            {
                "event": "feedback",
                "feedback_id": fid,
                "trace_id": body.trace_id,
                "session_id": trace["session_id"],
                "agentId": agent_id,
                "thumbs_down": body.thumbs_down,
                "comment_sanitized": comment_sanitized,
                "created_at": created_at.isoformat(),
            }
        ),
        flush=True,
    )
    return FeedbackResponse(id=fid, created_at=created_at)