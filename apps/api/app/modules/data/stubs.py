"""Local stand-ins for Member 1's core services (WBS 3.1.1 · Member 3). Delete after Day 6.

Same roles as core.storage (temp folder), core.events.emit() and core.approvals, so the data
module runs on its own until shared release 0.3 (Day 3). Swap the imports then; keep the
signatures in sync with core.
"""
from __future__ import annotations

import logging
import tempfile
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger("talia.data.stubs")

# ---------------------------------------------------------------- storage (temp folder)
_ROOT = Path(tempfile.gettempdir()) / "talia-data-stub"


@dataclass(frozen=True)
class StoredFile:
    id: str
    path: Path
    file_name: str
    size_bytes: int


def save(project_id: str, file_name: str, content: bytes) -> StoredFile:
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


def emit(project_id: str, agent: str, message: str, status: str = "succeeded", simulated: bool = True,
         **data: object):
    """Record one agent action. Returns the AgentEvent (validated against the contract)."""
    from app.schemas.common import AgentEvent  # shared release 0.1

    action = message.lower().replace(" ", "_")
    detail = ", ".join(f"{k}={v}" for k, v in data.items())
    event = AgentEvent(id=f"evt_{uuid.uuid4().hex[:10]}", agent=agent, scope={"project_id": project_id},
                       action=action, status=status, message=f"{message} ({detail})" if detail else message,
                       at=datetime.now(timezone.utc).isoformat(), simulated=simulated)
    EVENTS.insert(0, event)
    del EVENTS[MAX_EVENTS:]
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


_APPROVALS: dict[str, ApprovalRequest] = {}


def create_request(project_id: str, question: str, options: list[str], **context: object) -> ApprovalRequest:
    req = ApprovalRequest(f"apr_{uuid.uuid4().hex[:10]}", project_id, question, options, context=dict(context))
    _APPROVALS[req.id] = req
    return req


def decide(request_id: str, decision: str) -> ApprovalRequest:
    req = _APPROVALS[request_id]
    if decision not in req.options:
        raise ValueError(f"{decision!r} is not one of {req.options}")
    req.decision = decision
    return req
