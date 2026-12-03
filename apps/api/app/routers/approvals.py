# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/routers/approvals.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: Approvals API: GET/POST /api/approvals and POST /api/approvals/{id}/decide.
#
# Responsibilities:
#   - List with filters (status, projectId, workflowId).
#   - Create (used by modules through core/approvals.py, exposed for completeness).
#   - Decide → resumes the waiting module via callback.
#
# Implementation Steps:
#   1. Define routes and models.
#   2. Delegate to core/approvals.py.
#   3. pytest create/list/decide.
#
# Required Technologies:
#   - Python 3.12 (uv)
#   - FastAPI
#   - Pydantic v2
#
# Expected Interfaces:
#   - GET /api/approvals
#   - POST /api/approvals
#   - POST /api/approvals/{id}/decide
#
# Dependencies:
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Deciding a non-pending request → VALIDATION.
#
# Acceptance Criteria:
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#
# Testing Instructions:
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Approvals API over core/approvals.py: list, create, read and decide HumanApprovalRequests.

Modules normally create requests in-process with ``approvals.create_request`` (so they can attach
their resume handler); the POST route exists for completeness and for the UI's own questions.
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query, Request, status
from sqlmodel import Session

from app.core import approvals
from app.core.db import get_session
from app.core.errors import get_request_id
from app.schemas.common import (
    AgentName,
    AgentScope,
    ApiError,
    ApiSuccess,
    ApprovalOption,
    CamelModel,
    HumanApprovalRequest,
)

router = APIRouter(prefix="/api/approvals", tags=["approvals"])

SessionDep = Annotated[Session, Depends(get_session)]


class ApprovalCreate(CamelModel):
    agent: AgentName
    scope: AgentScope
    title: str
    question: str
    options: list[ApprovalOption] = []
    on_decide: str | None = None
    context: dict[str, Any] | None = None


class ApprovalDecision(CamelModel):
    status: approvals.Decision
    answer: str | None = None


def _err(*codes: tuple[int, str]) -> dict[int | str, dict[str, Any]]:
    return {code: {"model": ApiError, "description": name} for code, name in codes}


def _ok[T](request: Request, data: T) -> ApiSuccess[T]:
    return ApiSuccess[T](data=data, origin="user", request_id=get_request_id(request))


@router.get("", response_model=ApiSuccess[list[HumanApprovalRequest]], response_model_exclude_none=True)
def list_approvals(
    request: Request,
    session: SessionDep,
    status_filter: Annotated[approvals.ApprovalStatus | None, Query(alias="status")] = None,
    project_id: Annotated[str | None, Query(alias="projectId", max_length=40)] = None,
    workflow_id: Annotated[str | None, Query(alias="workflowId", max_length=40)] = None,
) -> ApiSuccess[list[HumanApprovalRequest]]:
    """Requests, newest first; the dashboard asks for ``status=pending``."""
    data = approvals.list_requests(
        status=status_filter, project_id=project_id, workflow_id=workflow_id, session=session
    )
    return _ok(request, data)


@router.post(
    "",
    response_model=ApiSuccess[HumanApprovalRequest],
    response_model_exclude_none=True,
    status_code=status.HTTP_201_CREATED,
    responses=_err((404, "NOT_FOUND"), (422, "VALIDATION")),
)
def create_approval(
    request: Request, body: ApprovalCreate, session: SessionDep
) -> ApiSuccess[HumanApprovalRequest]:
    """Create a pending request (emits an awaiting_approval event)."""
    data = approvals.create_request(
        agent=body.agent,
        title=body.title,
        question=body.question,
        options=body.options,
        project_id=body.scope.project_id,
        workflow_id=body.scope.workflow_id,
        on_decide=body.on_decide,
        context=body.context,
        session=session,
    )
    return _ok(request, data)


@router.get(
    "/{request_id}",
    response_model=ApiSuccess[HumanApprovalRequest],
    response_model_exclude_none=True,
    responses=_err((404, "NOT_FOUND")),
)
def get_approval(request: Request, request_id: str, session: SessionDep) -> ApiSuccess[HumanApprovalRequest]:
    return _ok(request, approvals.get(request_id, session=session))


@router.post(
    "/{request_id}/decide",
    response_model=ApiSuccess[HumanApprovalRequest],
    response_model_exclude_none=True,
    responses=_err((404, "NOT_FOUND"), (409, "VALIDATION (already decided)"), (422, "VALIDATION")),
)
def decide_approval(
    request: Request, request_id: str, body: ApprovalDecision, session: SessionDep
) -> ApiSuccess[HumanApprovalRequest]:
    """Approve, reject or answer; resumes the waiting module through its registered handler."""
    data = approvals.decide(request_id, body.status, body.answer, session=session)
    return _ok(request, data)
