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
        req = ApprovalRequest(core.id, project_id, question, options, context=dict(context), in_core=True)
    except Exception as exc:  # noqa: BLE001 — no database or no such project (module tests): keep it local
        log.info("approval kept in memory (%s)", type(exc).__name__)
        req = ApprovalRequest(f"apr_{uuid.uuid4().hex[:10]}", project_id, question, options,
                              context=dict(context))
    _APPROVALS[req.id] = req
    return req


def decide(request_id: str, decision: str) -> ApprovalRequest:
    req = _APPROVALS[request_id]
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
