# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/routers/events.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: GET /api/events/stream?projectId=|workflowId= — Server-Sent Events stream of
#   AgentEvent.
#
# Responsibilities:
#   - StreamingResponse with text/event-stream; heartbeat comments every ~15 s.
#   - Filter by scope.
#
# Implementation Steps:
#   1. Implement the SSE endpoint over events.subscribe().
#   2. Send each event as JSON (camelCase).
#   3. pytest with TestClient streaming.
#
# Required Technologies:
#   - FastAPI StreamingResponse
#   - SSE
#
# Expected Interfaces:
#   - GET /api/events/stream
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
#   - Proxy buffering (Caddy) must be disabled for this route.
#   - Client disconnect cleanup.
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

"""Agent activity: ``GET /api/events/stream`` (Server-Sent Events) and ``GET /api/events`` (recent
history for the activity drawer's first paint).

Each SSE frame carries ``id: <event id>`` and the camelCase AgentEvent as ``data``. The stream
starts with a ``retry`` hint and a ``: connected`` comment, sends ``: ping`` every
``HEARTBEAT_SECONDS`` and closes after ``MAX_STREAM_SECONDS``; EventSource then reconnects with
``Last-Event-ID`` and the missed events are replayed from the database, so nothing is lost.
Caddy flushes text/event-stream responses immediately; ``X-Accel-Buffering: no`` covers nginx.
"""

import asyncio
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from sqlmodel import Session

from app.core import events
from app.core.db import get_session
from app.core.errors import get_request_id
from app.schemas.common import AgentEvent, ApiSuccess

router = APIRouter(prefix="/api/events", tags=["events"])

SessionDep = Annotated[Session, Depends(get_session)]
ProjectQ = Annotated[str | None, Query(alias="projectId", max_length=40)]
WorkflowQ = Annotated[str | None, Query(alias="workflowId", max_length=40)]

HEARTBEAT_SECONDS = 15.0
MAX_STREAM_SECONDS = 600.0
RETRY_MS = 3000
REPLAY_LIMIT = 500


async def _stream(
    request: Request,
    project_id: str | None,
    workflow_id: str | None,
    last_event_id: str | None,
) -> AsyncIterator[str]:
    # Subscribe before replaying so nothing emitted in between is missed; duplicates are skipped.
    sub = events.register(project_id, workflow_id)
    loop = asyncio.get_running_loop()
    deadline = loop.time() + MAX_STREAM_SECONDS
    try:
        yield f"retry: {RETRY_MS}\n: connected\n\n"
        replayed: set[str] = set()
        if last_event_id:
            missed = await run_in_threadpool(
                events.history,
                project_id,
                workflow_id,
                after_id=last_event_id,
                limit=REPLAY_LIMIT,
            )
            for event in missed:
                replayed.add(event.id)
                yield events.encode_sse(event)
        while (remaining := deadline - loop.time()) > 0:
            try:
                event = await asyncio.wait_for(sub.queue.get(), timeout=min(HEARTBEAT_SECONDS, remaining))
            except TimeoutError:
                if await request.is_disconnected():
                    return
                if deadline - loop.time() > 0:
                    yield ": ping\n\n"
                continue
            if event.id not in replayed:
                yield events.encode_sse(event)
    finally:
        events.unregister(sub)


@router.get(
    "/stream",
    response_class=StreamingResponse,
    responses={200: {"content": {"text/event-stream": {}}, "description": "AgentEvent stream"}},
)
async def stream_events(
    request: Request,
    project_id: ProjectQ = None,
    workflow_id: WorkflowQ = None,
    last_event_id: Annotated[str | None, Header(alias="Last-Event-ID", max_length=40)] = None,
    last_event_q: Annotated[str | None, Query(alias="lastEventId", max_length=40)] = None,
) -> StreamingResponse:
    """Live AgentEvents for a project or workflow (no filter = every event, for the dashboard).

    ``lastEventId`` (query) does the same as the ``Last-Event-ID`` header for clients that open a
    new EventSource themselves (EventSource cannot set headers); the header wins when both are sent.
    """
    return StreamingResponse(
        _stream(request, project_id, workflow_id, last_event_id or last_event_q),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("", response_model=ApiSuccess[list[AgentEvent]], response_model_exclude_none=True)
def list_events(
    request: Request,
    session: SessionDep,
    project_id: ProjectQ = None,
    workflow_id: WorkflowQ = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> ApiSuccess[list[AgentEvent]]:
    """The latest events for a scope, oldest first (what the stream would have shown)."""
    data = events.history(project_id, workflow_id, limit=limit, session=session)
    return ApiSuccess[list[AgentEvent]](data=data, origin="computed", request_id=get_request_id(request))
