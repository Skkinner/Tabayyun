# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/approvals.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: Human approval service: modules create a HumanApprovalRequest and pause that step; the
#   decide endpoint resumes it through a registered callback.
#
# Responsibilities:
#   - create(agent, scope, title, question, options, on_decide=callback_key) →
#     HumanApprovalRequest (status pending) + emits an awaiting_approval AgentEvent.
#   - decide(id, status, answer) → persists and invokes the module callback registered under
#     callback_key.
#   - Callback registry: modules register handlers at import time of their router (e.g.
#     "data.cleaning.ambiguous").
#
# Implementation Steps:
#   1. Define signatures (D1 stub stores in memory).
#   2. Persist ApprovalRequestRow.
#   3. Implement callback registry and invocation.
#   4. pytest create → decide → callback.
#
# Required Technologies:
#   - SQLModel
#
# Expected Interfaces:
#   - create_request(...) -> HumanApprovalRequest
#   - decide(request_id, status, answer=None) -> HumanApprovalRequest
#   - register_handler(key, fn)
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
#   - Double decide → return existing decision (idempotent).
#   - Handler raises → request stays decided, error event emitted.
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

"""Human approvals: a module pauses a step by creating a request, and the decision resumes it.

Flow: ``create_request(..., on_decide="data.cleaning.ambiguous", context={...})`` stores the
request, emits an ``awaiting_approval`` AgentEvent and returns. When someone decides (POST
/api/approvals/{id}/decide), ``decide`` stores the decision, emits a follow-up event and calls the
handler the module registered under that key with ``(request, context)``.

Handlers are synchronous and run inside the decide request: keep them short and hand long work
to a background task. A handler that raises does not undo the decision; a ``failed`` event is
emitted instead. Deciding again with the same decision returns the stored one (idempotent); a
different decision on a decided request is rejected with VALIDATION (409).
"""

import logging
import uuid
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any, Literal

from sqlmodel import Session, col, select

from app.core import events
from app.core.db import ApprovalRequestRow, ProjectRow, get_engine, to_iso, utcnow
from app.core.errors import AppError, NotFoundError
from app.schemas.common import AgentName, AgentScope, ApprovalOption, HumanApprovalRequest

log = logging.getLogger(__name__)

Decision = Literal["approved", "rejected", "answered"]
ApprovalStatus = Literal["pending", "approved", "rejected", "answered"]
Handler = Callable[[HumanApprovalRequest, dict[str, Any]], None]

_handlers: dict[str, Handler] = {}


# ── Handler registry ─────────────────────────────────────────────────────────


def register_handler(key: str, fn: Handler) -> None:
    """Register the callback that resumes a paused step (call at import time of a module router)."""
    if key in _handlers and _handlers[key] is not fn:
        log.warning("Approval handler %r replaced", key)
    _handlers[key] = fn


def unregister_handler(key: str) -> None:
    _handlers.pop(key, None)


def has_handler(key: str) -> bool:
    return key in _handlers


# ── Mapping ──────────────────────────────────────────────────────────────────


def to_contract(row: ApprovalRequestRow) -> HumanApprovalRequest:
    return HumanApprovalRequest.model_validate(
        {
            "id": row.id,
            "agent": row.agent,
            "scope": AgentScope(project_id=row.project_id, workflow_id=row.workflow_id),
            "title": row.title,
            "question": row.question,
            "options": row.options,
            "status": row.status,
            "answer": row.answer,
            "decided_at": to_iso(row.decided_at) if row.decided_at else None,
        }
    )


@contextmanager
def _session(session: Session | None) -> Iterator[Session]:
    if session is not None:
        yield session
        return
    with Session(get_engine()) as own:
        yield own


def _load(session: Session, request_id: str) -> ApprovalRequestRow:
    row = session.get(ApprovalRequestRow, request_id)
    if row is None:
        raise NotFoundError("Approval request", request_id)
    return row


# ── Create / read ────────────────────────────────────────────────────────────


def create_request(
    *,
    agent: AgentName,
    title: str,
    question: str,
    options: list[ApprovalOption] | list[dict[str, str]] | None = None,
    project_id: str | None = None,
    workflow_id: str | None = None,
    on_decide: str | None = None,
    context: dict[str, Any] | None = None,
    simulated: bool = False,
    session: Session | None = None,
) -> HumanApprovalRequest:
    """Store a pending request and emit an ``awaiting_approval`` event for it.

    ``on_decide`` names a handler registered with ``register_handler``; ``context`` (JSON) is
    handed back to it so the module knows which step to resume.
    """
    if (project_id is None) == (workflow_id is None):
        raise AppError("VALIDATION", "Send exactly one of projectId or workflowId.")
    if not title.strip() or not question.strip():
        raise AppError("VALIDATION", "Title and question are required.")
    opts = [ApprovalOption.model_validate(o).model_dump() for o in options or []]
    if len({o["value"] for o in opts}) != len(opts):
        raise AppError("VALIDATION", "Option values must be unique.")
    if on_decide is not None and not has_handler(on_decide):
        # Allowed (the module may register later, e.g. after a restart) but worth a warning.
        log.warning("Approval created with unregistered handler %r", on_decide)

    with _session(session) as s:
        if project_id is not None and s.get(ProjectRow, project_id) is None:
            raise NotFoundError("Project", project_id)
        row = ApprovalRequestRow(
            id=f"apr_{uuid.uuid4().hex[:12]}",
            project_id=project_id,
            workflow_id=workflow_id,
            agent=agent,
            title=title.strip(),
            question=question.strip(),
            options=opts,
            status="pending",
            handler_key=on_decide,
            context=context,
            created_at=utcnow(),
        )
        s.add(row)
        s.commit()
        s.refresh(row)
        request = to_contract(row)
        events.emit(
            events.new_event(
                agent,
                request.title,
                "awaiting_approval",
                project_id=project_id,
                workflow_id=workflow_id,
                message=request.question,
                approval_request_id=request.id,
                simulated=simulated,
            ),
            session=s,
        )
    return request


def get(request_id: str, session: Session | None = None) -> HumanApprovalRequest:
    with _session(session) as s:
        return to_contract(_load(s, request_id))


def list_requests(
    *,
    status: ApprovalStatus | None = None,
    project_id: str | None = None,
    workflow_id: str | None = None,
    session: Session | None = None,
) -> list[HumanApprovalRequest]:
    """Requests for a scope, newest first."""
    with _session(session) as s:
        query = select(ApprovalRequestRow).order_by(col(ApprovalRequestRow.created_at).desc())
        if status is not None:
            query = query.where(ApprovalRequestRow.status == status)
        if project_id is not None:
            query = query.where(ApprovalRequestRow.project_id == project_id)
        if workflow_id is not None:
            query = query.where(ApprovalRequestRow.workflow_id == workflow_id)
        return [to_contract(r) for r in s.exec(query).all()]


# ── Decide ───────────────────────────────────────────────────────────────────


def _validate_decision(row: ApprovalRequestRow, status: str, answer: str | None) -> None:
    if status not in ("approved", "rejected", "answered"):
        raise AppError("VALIDATION", "Status must be approved, rejected or answered.")
    if status == "answered":
        if not answer:
            raise AppError("VALIDATION", "An answer is required.")
        values = [o["value"] for o in row.options]
        if values and answer not in values:
            raise AppError("VALIDATION", "The answer is not one of the options.", {"allowed": values})


def decide(
    request_id: str,
    status: Decision,
    answer: str | None = None,
    *,
    session: Session | None = None,
) -> HumanApprovalRequest:
    """Record the decision, emit an event and resume the waiting module through its handler."""
    with _session(session) as s:
        row = _load(s, request_id)
        answer = answer.strip() if answer and answer.strip() else None
        if row.status != "pending":
            if row.status == status and row.answer == answer:
                return to_contract(row)  # same decision again: idempotent
            raise AppError(
                "VALIDATION",
                "This request has already been decided.",
                {"status": row.status},
                status_code=409,
            )
        _validate_decision(row, status, answer)

        row.status = status
        row.answer = answer
        row.decided_at = utcnow()
        s.add(row)
        s.commit()
        s.refresh(row)
        request = to_contract(row)
        handler_key, context = row.handler_key, dict(row.context or {})
        scope = {"project_id": row.project_id, "workflow_id": row.workflow_id}

        events.emit(
            events.new_event(
                request.agent,
                f"Decision: {request.title}",
                "succeeded" if status != "rejected" else "warning",
                message=request.answer or status,
                approval_request_id=request.id,
                **scope,
            ),
            session=s,
        )
        _run_handler(s, request, handler_key, context, scope)
    return request


def _run_handler(
    session: Session,
    request: HumanApprovalRequest,
    handler_key: str | None,
    context: dict[str, Any],
    scope: dict[str, str | None],
) -> None:
    if handler_key is None:
        return
    handler = _handlers.get(handler_key)
    if handler is None:
        log.error("No approval handler registered for %r (request %s)", handler_key, request.id)
        message = "The waiting step could not be resumed (no handler registered)."
    else:
        try:
            handler(request, context)
            return
        except Exception:  # noqa: BLE001 — the decision stands; report the failure as an event
            log.exception("Approval handler %r failed (request %s)", handler_key, request.id)
            message = "The waiting step failed to resume. Please try again from the module."
    events.emit(
        events.new_event(
            request.agent,
            f"Resume failed: {request.title}",
            "failed",
            message=message,
            approval_request_id=request.id,
            **scope,
        ),
        session=session,
    )
