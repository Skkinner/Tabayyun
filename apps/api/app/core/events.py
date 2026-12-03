# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/events.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h); 1.2.4 Agent
#   event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Thu 3 Dec 2026 (Days 1–3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: Agent event bus: emit() persists AgentEvent and pushes it to SSE subscribers filtered
#   by projectId / workflowId.
#
# Responsibilities:
#   - Day 1 stub: emit(event) accepts an AgentEvent and logs it (shared release 0.1).
#   - Day 3: persist to agent_events and fan out to in-process async subscriber queues.
#   - subscribe(scope) async generator used by routers/events.py.
#
# Implementation Steps:
#   1. Release the stub signature on D1.
#   2. Implement persistence + in-memory pub/sub (single API process is enough for this sprint).
#   3. pytest with TestClient streaming.
#
# Required Technologies:
#   - asyncio queues
#   - SQLModel
#
# Expected Interfaces:
#   - emit(event: AgentEvent) -> AgentEvent
#   - subscribe(project_id=None, workflow_id=None) -> AsyncIterator[AgentEvent]
#
# Dependencies:
#   - [WBS 1.1.4 depends on] 1.1.2
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Slow subscriber must not block emitters (bounded queue, drop oldest).
#   - Events from background tasks after client disconnect.
#
# Acceptance Criteria:
#   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
#     events.emit() accepts AgentEvent.
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#   - Events appear in the stream within 1 s.
#
# Testing Instructions:
#   - [WBS 1.1.4] Locale persistence test.
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Agent event bus: ``emit`` persists an AgentEvent and pushes it to live SSE subscribers.

One API process is enough for this sprint, so fan-out is in memory: every subscriber owns a
bounded ``asyncio.Queue`` on its event loop. ``emit`` is synchronous and thread-safe, so it works
from sync routes (threadpool), async routes and background tasks alike; a slow subscriber never
blocks it (when its queue is full the oldest event is dropped, and the client can catch up from the
database with Last-Event-ID). Persistence failures are logged, never raised to the emitting agent.
"""

import asyncio
import logging
import threading
import uuid
from collections.abc import AsyncIterator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime

from sqlmodel import Session, col, select

from app.core.db import AgentEventRow, get_engine, to_iso, utcnow
from app.schemas.common import AgentEvent, AgentName, AgentScope, ArtifactLink

log = logging.getLogger(__name__)

QUEUE_SIZE = 256
EventStatus = str  # queued | running | succeeded | warning | failed | awaiting_approval


# ── Building and storing events ──────────────────────────────────────────────


def new_event(
    agent: AgentName,
    action: str,
    status: EventStatus,
    *,
    project_id: str | None = None,
    workflow_id: str | None = None,
    progress: float | None = None,
    message: str | None = None,
    artifact: ArtifactLink | dict[str, str] | None = None,
    approval_request_id: str | None = None,
    simulated: bool = False,
) -> AgentEvent:
    """An AgentEvent with a fresh id and timestamp (validated against the contract)."""
    return AgentEvent.model_validate(
        {
            "id": f"evt_{uuid.uuid4().hex[:12]}",
            "agent": agent,
            "scope": AgentScope(project_id=project_id, workflow_id=workflow_id),
            "action": action,
            "status": status,
            "progress": progress,
            "artifact": artifact,
            "message": message,
            "approval_request_id": approval_request_id,
            "at": to_iso(utcnow()),
            "simulated": simulated,
        }
    )


def to_row(event: AgentEvent) -> AgentEventRow:
    return AgentEventRow(
        id=event.id,
        project_id=event.scope.project_id,
        workflow_id=event.scope.workflow_id,
        agent=event.agent,
        action=event.action,
        status=event.status,
        progress=event.progress,
        artifact=event.artifact.model_dump() if event.artifact else None,
        message=event.message,
        approval_request_id=event.approval_request_id,
        simulated=event.simulated,
        at=datetime.fromisoformat(event.at.replace("Z", "+00:00")),
    )


def to_contract(row: AgentEventRow) -> AgentEvent:
    return AgentEvent.model_validate(
        {
            "id": row.id,
            "agent": row.agent,
            "scope": AgentScope(project_id=row.project_id, workflow_id=row.workflow_id),
            "action": row.action,
            "status": row.status,
            "progress": row.progress,
            "artifact": row.artifact,
            "message": row.message,
            "approval_request_id": row.approval_request_id,
            "at": to_iso(row.at),
            "simulated": row.simulated,
        }
    )


@contextmanager
def _session(session: Session | None) -> Iterator[Session]:
    if session is not None:
        yield session
        return
    with Session(get_engine()) as own:
        yield own


# ── Subscribers ──────────────────────────────────────────────────────────────


@dataclass(eq=False)
class Subscriber:
    loop: asyncio.AbstractEventLoop
    project_id: str | None = None
    workflow_id: str | None = None
    queue: asyncio.Queue[AgentEvent] = field(default_factory=lambda: asyncio.Queue(QUEUE_SIZE))
    dropped: int = 0

    def wants(self, event: AgentEvent) -> bool:
        if self.project_id is not None and event.scope.project_id != self.project_id:
            return False
        if self.workflow_id is not None and event.scope.workflow_id != self.workflow_id:
            return False
        return True

    def _put(self, event: AgentEvent) -> None:
        """Runs on the subscriber's loop. Full queue → drop the oldest event."""
        if self.queue.full():
            self.queue.get_nowait()
            self.dropped += 1
        self.queue.put_nowait(event)


_subscribers: set[Subscriber] = set()
_lock = threading.Lock()


def subscriber_count() -> int:
    with _lock:
        return len(_subscribers)


def publish(event: AgentEvent) -> None:
    """Push to every live subscriber whose scope matches (no persistence)."""
    with _lock:
        targets = [s for s in _subscribers if s.wants(event)]
    for sub in targets:
        try:
            sub.loop.call_soon_threadsafe(sub._put, event)
        except RuntimeError:  # loop closed: the subscriber is gone
            with _lock:
                _subscribers.discard(sub)


def register(project_id: str | None = None, workflow_id: str | None = None) -> Subscriber:
    """Register a subscriber on the running loop. Pair with ``unregister`` (``subscribe`` does)."""
    sub = Subscriber(asyncio.get_running_loop(), project_id, workflow_id)
    with _lock:
        _subscribers.add(sub)
    return sub


def unregister(sub: Subscriber) -> None:
    with _lock:
        _subscribers.discard(sub)
    if sub.dropped:
        log.warning("SSE subscriber was too slow; %d events dropped", sub.dropped)


async def subscribe(
    project_id: str | None = None, workflow_id: str | None = None
) -> AsyncIterator[AgentEvent]:
    """Live events for a scope (no scope = every event), until the consumer stops iterating."""
    sub = register(project_id, workflow_id)
    try:
        while True:
            yield await sub.queue.get()
    finally:
        unregister(sub)


# ── Emit and history ─────────────────────────────────────────────────────────


def emit(event: AgentEvent, session: Session | None = None) -> AgentEvent:
    """Persist ``event`` and push it to subscribers. Never raises into the calling agent."""
    try:
        with _session(session) as s:
            s.add(to_row(event))
            s.commit()
    except Exception:  # noqa: BLE001 — an agent must not fail because the log write failed
        log.exception("Could not persist agent event %s (%s)", event.id, event.action)
        if session is not None:
            session.rollback()
    publish(event)
    return event


def history(
    project_id: str | None = None,
    workflow_id: str | None = None,
    *,
    after_id: str | None = None,
    limit: int = 50,
    session: Session | None = None,
) -> list[AgentEvent]:
    """Stored events for a scope, oldest first. ``after_id`` returns only events emitted after it
    (SSE Last-Event-ID replay); otherwise the latest ``limit`` events."""
    with _session(session) as s:
        query = select(AgentEventRow)
        if project_id is not None:
            query = query.where(AgentEventRow.project_id == project_id)
        if workflow_id is not None:
            query = query.where(AgentEventRow.workflow_id == workflow_id)
        if after_id is not None:
            anchor = s.exec(select(AgentEventRow.seq).where(AgentEventRow.id == after_id)).first()
            if anchor is None:
                return []
            query = query.where(col(AgentEventRow.seq) > anchor).order_by(col(AgentEventRow.seq))
            rows = list(s.exec(query.limit(limit)).all())
        else:
            query = query.order_by(col(AgentEventRow.seq).desc()).limit(limit)
            rows = list(reversed(s.exec(query).all()))
        return [to_contract(r) for r in rows]


def encode_sse(event: AgentEvent) -> str:
    """One SSE frame: the event id (for Last-Event-ID) and the camelCase contract JSON."""
    data = event.model_dump_json(by_alias=True, exclude_none=True)
    return f"id: {event.id}\ndata: {data}\n\n"
