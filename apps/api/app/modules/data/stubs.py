"""Adapter between the data module and Member 1's core services (WBS 3.1.1 · Member 3).

Events always go to core.events (SSE drawer). Approvals go to core.approvals when the project
exists in the database, and fall back to an in-memory request otherwise (module tests run without
a database). Uploads use core.storage in the router; `save` here is the fallback for the same case.
"""
from __future__ import annotations

import logging
import re
import tempfile
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger("talia.data.stubs")

# ---------------------------------------------------------------- storage (temp folder)
_ROOT = Path(tempfile.gettempdir()) / "talia-data-stub"
_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


@dataclass(frozen=True)
class StoredFile:
    id: str
    path: Path
    file_name: str
    size_bytes: int


def save(project_id: str, file_name: str, content: bytes) -> StoredFile:
    if not _SAFE_ID.match(project_id):   # the id becomes a folder name: no "..", slashes or drives
        raise ValueError(f"invalid project id {project_id!r}")
    folder = _ROOT / project_id
    folder.mkdir(parents=True, exist_ok=True)
    file_id = f"file_{uuid.uuid4().hex[:10]}"
    path = folder / f"{file_id}_{Path(file_name).name}"
    path.write_bytes(content)
    return StoredFile(file_id, path, file_name, len(content))


def open_file(stored: StoredFile) -> bytes:
    return stored.path.read_bytes()


def delete(stored: StoredFile) -> None:
    stored.path.unlink(missing_ok=True)


# ---------------------------------------------------------------- events (in memory, contract shape)
# Every event is an AgentEvent from app.schemas.common (Contracts v1), the same shape the web's
# emitAgentEvent() and the Watch-Me-Work drawer use. core.events (shared release 0.3) replaces
# this list with the real bus; callers keep the same emit(...) call.
EVENTS: list = []
MAX_EVENTS = 200


def emit(project_id: str, agent: str, message: str, status: str = "succeeded", simulated: bool = False,
         **data: object):
    """Record one agent action. Returns the AgentEvent (validated against the contract).

    simulated=False by default: every caller reports a computed result (profiling, cleaning,
    matching, OCR). Pass True only for a fixture or a demo stand-in.
    """
    from app.schemas.common import AgentEvent  # shared release 0.1

    action = message.lower().replace(" ", "_")
    detail = ", ".join(f"{k}={v}" for k, v in data.items())
    event = AgentEvent(id=f"evt_{uuid.uuid4().hex[:10]}", agent=agent, scope={"project_id": project_id},
                       action=action, status=status, message=f"{message} ({detail})" if detail else message,
                       at=datetime.now(timezone.utc).isoformat(), simulated=simulated)
    EVENTS.insert(0, event)
    del EVENTS[MAX_EVENTS:]
    from app.core import events as core_events  # the shared bus: persisted and pushed to SSE

    core_events.emit(core_events.new_event(agent, action, status, project_id=project_id,  # type: ignore[arg-type]
                                           message=event.message, simulated=simulated))
    log.info("event project=%s agent=%s %s %s", project_id, agent, message, data or "")
    return event


# ---------------------------------------------------------------- approvals (in memory)
@dataclass
class ApprovalRequest:
    id: str
    project_id: str
    question: str
    options: list[str]
    decision: str | None = None
    context: dict = field(default_factory=dict)
    in_core: bool = False   # stored by core.approvals (shows in the approvals API and the drawer)


_APPROVALS: dict[str, ApprovalRequest] = {}


def create_request(project_id: str, question: str, options: list[str], *, agent: str = "cleaning",
                   on_decide: str | None = None, **context: object) -> ApprovalRequest:
    """on_decide: the approval handler (approvals_bridge) that applies a decision made from the
    approvals API or the drawer back to the cleaning or matching session."""
    from app.core import approvals as core_approvals

    try:
        core = core_approvals.create_request(
            agent=agent, title=question[:120], question=question,  # type: ignore[arg-type]
            options=[{"value": o, "label": o} for o in options], project_id=project_id,
            on_decide=on_decide,
            context={k: v for k, v in context.items() if isinstance(v, (str, int, float, bool))})
        req = ApprovalRequest(core.id, project_id, question, options,
                              context=dict(context, on_decide=on_decide), in_core=True)
    except Exception as exc:  # noqa: BLE001 — no database or no such project (module tests): keep it local
        log.info("approval kept in memory (%s)", type(exc).__name__)
        req = ApprovalRequest(f"apr_{uuid.uuid4().hex[:10]}", project_id, question, options,
                              context=dict(context, on_decide=on_decide))
    _APPROVALS[req.id] = req
    return req


def decide(request_id: str, decision: str) -> ApprovalRequest | None:
    req = _APPROVALS.get(request_id)
    if req is None:   # closed as superseded, or from before a restart: nothing to tell core
        return None
    if decision not in req.options:
        raise ValueError(f"{decision!r} is not one of {req.options}")
    req.decision = decision
    if req.in_core:
        from app.core import approvals as core_approvals

        try:
            status = "approved" if decision in ("approved", "accepted") else decision
            core_approvals.decide(request_id, status)  # type: ignore[arg-type]
        except Exception as exc:  # noqa: BLE001 — e.g. 409 when an undone decision is changed
            log.warning("core approval %s not updated: %s", request_id, exc)
    return req


SUPERSEDED = "Superseded: the step ran again with a new plan."


LIVE = ("pending", "approved", "rejected")   # a request that still counts (not closed as superseded)


def adopt_requests(project_id: str, handler_key: str, id_field: str, **match: object) -> dict[str, tuple]:
    """This module's live requests for one session, by `context[id_field]` (operation or match id):
    {id: (request_id, status, context)}, the newest per id.

    Review fix (restart): a session planned again reuses its open questions, and sees answers given
    in the approvals list while the session was not in memory, instead of opening new questions.
    Adopted core requests are registered here so later decisions still reach core.
    """
    found: dict[str, tuple] = {}
    for rid, req in _APPROVALS.items():   # in-memory fallback (module tests), oldest first
        if (req.project_id == project_id and req.context.get("on_decide") == handler_key
                and all(req.context.get(k) == v for k, v in match.items())):
            status = "pending" if req.decision is None else (
                "approved" if req.decision in ("approved", "accepted") else "rejected")
            found[str(req.context.get(id_field))] = (rid, status, req.context)
    try:
        from sqlmodel import Session, select

        from app.core.db import ApprovalRequestRow, get_engine

        with Session(get_engine()) as s:
            rows = s.exec(select(ApprovalRequestRow).where(
                ApprovalRequestRow.project_id == project_id,
                ApprovalRequestRow.handler_key == handler_key,
                ApprovalRequestRow.status.in_(LIVE))   # type: ignore[attr-defined]
                .order_by(ApprovalRequestRow.created_at)).all()
            for row in rows:
                ctx = dict(row.context or {})
                if all(ctx.get(k) == v for k, v in match.items()):
                    found[str(ctx.get(id_field))] = (row.id, row.status, ctx)
                    if row.id not in _APPROVALS:
                        decision = None if row.status == "pending" else row.status
                        _APPROVALS[row.id] = ApprovalRequest(
                            row.id, project_id, row.question, [o.get("value", "") for o in row.options],
                            decision=decision, context=dict(ctx, on_decide=handler_key), in_core=True)
    except Exception as exc:  # noqa: BLE001 — no database (module tests): memory only
        log.debug("core approvals not read: %s", type(exc).__name__)
    return found


def close_open_requests(project_id: str, handler_key: str, keep: frozenset[str] = frozenset(),
                        **match: object) -> int:
    """Close this module's pending approval requests for one session before it is planned again
    (review item 3: running matching again left the old requests pending, 48 for 16 questions).

    Closed as "answered" with a note, without running the handler, so nothing is decided by it.
    Works on core (finds them by handler key, project and context, also after a restart) and on the
    in-memory fallback. Returns how many were closed.
    """
    closed = 0
    for rid, req in list(_APPROVALS.items()):
        if (rid not in keep and req.project_id == project_id and req.decision is None
                and req.context.get("on_decide") == handler_key
                and all(req.context.get(k) == v for k, v in match.items())):
            del _APPROVALS[rid]
            closed += 1
    try:
        from sqlmodel import Session, select

        from app.core.db import ApprovalRequestRow, get_engine, utcnow

        with Session(get_engine()) as s:
            rows = s.exec(select(ApprovalRequestRow).where(
                ApprovalRequestRow.project_id == project_id,
                ApprovalRequestRow.status == "pending",
                ApprovalRequestRow.handler_key == handler_key)).all()
            for row in rows:
                ctx = row.context or {}
                if row.id not in keep and all(ctx.get(k) == v for k, v in match.items()):
                    row.status, row.answer, row.decided_at = "answered", SUPERSEDED, utcnow()
                    s.add(row)
                    closed += 1
            s.commit()
    except Exception as exc:  # noqa: BLE001 — no database (module tests): memory only
        log.debug("core approvals not closed: %s", type(exc).__name__)
    return closed
