"""Local stand-ins for M1's core services until shared releases 0.2/0.3 (WBS 4.1.1).

Owner: Member 4 (feature/watch-me-work). Delete after Day 6 integration.

Every function keeps the signature documented in apps/api/app/core/*.py so the swap is an
import change only:

    core.llm.complete_structured   -> swapped in release 0.2 (agents call app.core.llm directly)
    core.storage.save/open/delete  -> save / open_for_module / delete
    core.events.emit               -> emit
    core.approvals.create_request  -> create_request / decide
    core.errors.AppError           -> AppError
    core.db.engine / get_session   -> engine / get_session

Environment:
    LLM_MODE=mock|live   read through app.core.config (mock without ANTHROPIC_API_KEY)
    WMW_DB_URL           (default sqlite file in the system temp folder)
    WMW_STORAGE_DIR      (default <temp>/talia-wmw-storage)
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import tempfile
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

from sqlmodel import Session, SQLModel, create_engine

log = logging.getLogger("talia.wmw.stubs")

FIXTURES = Path(__file__).parent / "fixtures"


ErrorCode = Literal[
    "VALIDATION",
    "UNSUPPORTED_FILE",
    "FILE_TOO_LARGE",
    "UPLOAD_FAILED",
    "NOT_FOUND",
    "INSUFFICIENT_DATA",
    "MISSING_TARGET",
    "SANDBOX_FAILED",
    "UNKNOWN",
]


def now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


# ------------------------------------------------------------------ errors


class AppError(Exception):
    def __init__(self, code: ErrorCode, message: str, details: dict | None = None, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details
        self.status = status


# ------------------------------------------------------------------ llm


def llm_mode() -> Literal["mock", "live"]:
    """The gateway's effective mode (release 0.2): mock when LLM_MODE=mock or no API key."""
    from app.core.config import get_settings

    return get_settings().llm_mode


def load_fixture(name: str) -> Any:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ storage


@dataclass
class StoredFile:
    id: str
    name: str
    mime_type: str
    size_bytes: int
    path: Path
    scope: dict = field(default_factory=dict)


_FILES: dict[str, StoredFile] = {}


def _storage_dir() -> Path:
    d = Path(os.environ.get("WMW_STORAGE_DIR", Path(tempfile.gettempdir()) / "talia-wmw-storage"))
    d.mkdir(parents=True, exist_ok=True)
    return d


def save(
    data: bytes, *, name: str, mime_type: str, module: str = "wmw", workflow_id: str | None = None
) -> StoredFile:
    fid = new_id("file")
    folder = _storage_dir() / (workflow_id or "unscoped")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / fid  # random name, never the user's file name
    path.write_bytes(data)
    f = StoredFile(fid, name, mime_type, len(data), path, {"module": module, "workflowId": workflow_id})
    _FILES[fid] = f
    return f


_FILE_ID = re.compile(r"file_[0-9a-f]{10}")


def _on_disk(file_id: str) -> Path | None:
    """Find a stored file by its id after an API restart (``_FILES`` is memory only).

    Files live at ``<storage>/<workflow id or unscoped>/<file id>``; the id is checked first so
    it can never point outside the storage folder.
    """
    if not _FILE_ID.fullmatch(file_id):
        return None
    return next((p for p in _storage_dir().glob(f"*/{file_id}") if p.is_file()), None)


def open_for_module(file_id: str, module: str = "wmw") -> Path:
    f = _FILES.get(file_id)
    if f:
        if f.scope.get("module") != module:
            raise AppError("NOT_FOUND", "File not found", status=404)
        return f.path
    path = _on_disk(file_id) if module == "wmw" else None  # only this module writes here
    if path is None:
        raise AppError("NOT_FOUND", "File not found", status=404)
    return path


def delete(file_id: str) -> None:
    f = _FILES.pop(file_id, None)
    path = f.path if f else _on_disk(file_id)
    if path:
        path.unlink(missing_ok=True)


def delete_for_workflow(workflow_id: str) -> None:
    for fid in [k for k, v in _FILES.items() if v.scope.get("workflowId") == workflow_id]:
        delete(fid)
    shutil.rmtree(_storage_dir() / workflow_id, ignore_errors=True)


# ------------------------------------------------------------------ events


EVENTS: list[dict] = []


def emit(event: dict) -> dict:
    """Accepts an AgentEvent-shaped dict (camelCase); fills id/at.

    Also published on the platform event bus (app.core.events: persisted and streamed over
    SSE), so the analysis page and the activity drawer see progress while an agent runs.
    ``EVENTS`` keeps a local copy for tests.
    """
    e = {"id": new_id("evt"), "at": now_iso(), "simulated": llm_mode() == "mock", **event}
    EVENTS.append(e)
    log.info("agent event %s %s %s", e.get("agent"), e.get("action"), e.get("status"))
    _publish(e)
    return e


def _publish(e: dict) -> None:
    """Forward to core.events.emit; never fails the agent (core logs its own write errors)."""
    try:
        from app.core import events as core_events
        from app.schemas.common import AgentEvent

        core_events.emit(AgentEvent.model_validate(e))
    except Exception:  # noqa: BLE001 — events are best-effort for the module
        log.warning("Could not publish agent event %s", e.get("action"), exc_info=True)


# ------------------------------------------------------------------ approvals


APPROVALS: dict[str, dict] = {}
_HANDLERS: dict[str, Callable[[dict], None]] = {}


def register_handler(key: str, fn: Callable[[dict], None]) -> None:
    _HANDLERS[key] = fn


def create_request(
    *, agent: str, scope: dict, title: str, question: str, options: list[dict], handler: str | None = None
) -> dict:
    req = {
        "id": new_id("apr"),
        "agent": agent,
        "scope": scope,
        "title": title,
        "question": question,
        "options": options,
        "status": "pending",
        "_handler": handler,
    }
    APPROVALS[req["id"]] = req
    emit(
        {
            "agent": agent,
            "scope": scope,
            "action": title,
            "status": "awaiting_approval",
            "approvalRequestId": req["id"],
        }
    )
    return req


def decide(request_id: str, status: str, answer: str | None = None) -> dict:
    req = APPROVALS.get(request_id)
    if not req:
        raise AppError("NOT_FOUND", "Approval request not found", status=404)
    req.update(status=status, answer=answer, decidedAt=now_iso())
    if req.get("_handler") in _HANDLERS:
        _HANDLERS[req["_handler"]](req)
    return req


# ------------------------------------------------------------------ db


_DB_URL = os.environ.get("WMW_DB_URL", f"sqlite:///{Path(tempfile.gettempdir()) / 'talia-wmw.db'}")
engine = create_engine(
    _DB_URL, connect_args={"check_same_thread": False} if _DB_URL.startswith("sqlite") else {}
)


def create_all() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
