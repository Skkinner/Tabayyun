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


# ---------------------------------------------------------------- events (log only)
def emit(project_id: str, agent: str, message: str, **data: object) -> None:
    log.info("event project=%s agent=%s %s %s", project_id, agent, message, data or "")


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
