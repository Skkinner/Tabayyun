# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/storage.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.3 File storage and upload endpoint (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Implemented — WBS 1.2.3 (Thu 3 Dec, ahead of the Day 5 slot; see Q04)
#
# Purpose: Private file storage on a volume: random storage names, per-project folders, metadata
#   rows, server-side reads only, cascade delete.
#
# Responsibilities:
#   - save(upload, project_id | workflow_id, owner_module) → file id + metadata.
#   - Validate type and size against per-module limits; raise UNSUPPORTED_FILE / FILE_TOO_LARGE.
#   - open_for_module(file_id, module) for server-side reads; files are never served publicly.
#   - delete_for_project(project_id) and delete(file_id) with logging (used by WMW to delete
#     recordings).
#
# Implementation Steps:
#   1. Define the function signatures first (stub with a temp folder on D1 for M3/M4).
#   2. Implement random names (uuid) and per-project folders.
#   3. Persist StoredFile rows.
#   4. pytest for validation and delete.
#
# Required Technologies:
#   - FastAPI UploadFile
#   - pathlib
#   - SQLModel
#
# Expected Interfaces:
#   - save(...) -> StoredFile
#   - open_for_module(file_id, module) -> path/stream
#   - delete(file_id)
#   - delete_for_project(project_id)
#
# Dependencies:
#   - [WBS 1.2.3 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Path traversal in original file names (never used on disk).
#   - Disk full → UPLOAD_FAILED.
#   - Plan schedules this on Day 5 but dependents expect it on Day 3 — see docs/open-questions.md.
#
# Acceptance Criteria:
#   - [WBS 1.2.3] Rejects wrong type/size with ErrorCode; files never served publicly; delete
#     cascades.
#
# Testing Instructions:
#   - [WBS 1.2.3] pytest for validation and delete.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Private file storage on the STORAGE_DIR volume.

Layout: ``<STORAGE_DIR>/projects/<project_id>/<uuid>.<ext>`` and
``<STORAGE_DIR>/workflows/<workflow_id>/<uuid>.<ext>``. Names on disk are random and the extension
comes from the validated kind, so the client's file name never reaches the filesystem. Nothing here
is mounted as static files: modules read bytes server-side through ``open_for_module``.

Validation order: owner module and scope → extension → declared MIME type → size (streamed, so a
large upload is cut off without being held in memory) → content signature. Every rejection is an
``AppError`` with the contract ErrorCode (VALIDATION, UNSUPPORTED_FILE, FILE_TOO_LARGE,
UPLOAD_FAILED); messages never echo file contents.
"""

import hashlib
import logging
import re
import shutil
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Literal, get_args

from fastapi import UploadFile
from sqlmodel import Session, col, select
from sqlmodel import delete as sql_delete

from app.core.config import get_settings
from app.core.db import StoredFile, utcnow
from app.core.errors import AppError, NotFoundError

log = logging.getLogger(__name__)

OwnerModule = Literal["discovery", "data", "wmw"]
OWNER_MODULES: tuple[str, ...] = get_args(OwnerModule)

CHUNK = 1024 * 1024
MB = 1024 * 1024
_SCOPE_ID = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


@dataclass(frozen=True)
class KindSpec:
    extensions: tuple[str, ...]
    mime_types: frozenset[str]
    # (offset, prefix) pairs; any match passes. Empty = text kind (checked for NUL bytes instead).
    signatures: tuple[tuple[int, bytes], ...] = ()

    @property
    def is_text(self) -> bool:
        return not self.signatures


_ZIP = ((0, b"PK\x03\x04"),)
# Browsers and OSes disagree on MIME types for office and text files (Windows sends
# application/vnd.ms-excel for .csv); octet-stream is what many clients send when unsure. The
# signature check below is what actually guards binary kinds.
_GENERIC = frozenset({"application/octet-stream"})

KINDS: dict[str, KindSpec] = {
    "csv": KindSpec(
        (".csv",),
        _GENERIC | {"text/csv", "text/plain", "application/csv", "application/vnd.ms-excel"},
    ),
    "txt": KindSpec((".txt",), _GENERIC | {"text/plain"}),
    "md": KindSpec((".md",), _GENERIC | {"text/markdown", "text/x-markdown", "text/plain"}),
    "xlsx": KindSpec(
        (".xlsx",),
        _GENERIC | {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"},
        _ZIP,
    ),
    "docx": KindSpec(
        (".docx",),
        _GENERIC | {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"},
        _ZIP,
    ),
    "pdf": KindSpec((".pdf",), _GENERIC | {"application/pdf"}, ((0, b"%PDF-"),)),
    "png": KindSpec((".png",), frozenset({"image/png"}), ((0, b"\x89PNG\r\n\x1a\n"),)),
    "jpeg": KindSpec((".jpg", ".jpeg"), frozenset({"image/jpeg"}), ((0, b"\xff\xd8\xff"),)),
    "webp": KindSpec((".webp",), frozenset({"image/webp"}), ((8, b"WEBP"),)),
    "mp4": KindSpec((".mp4",), frozenset({"video/mp4"}), ((4, b"ftyp"),)),
    "webm": KindSpec((".webm",), frozenset({"video/webm"}), ((0, b"\x1a\x45\xdf\xa3"),)),
}

# Accepted kinds and their size limit in MB, per owner module (plan sections on each module's
# inputs). MAX_UPLOAD_MB is a global ceiling on top of these.
MODULE_LIMITS_MB: dict[str, dict[str, int]] = {
    # Governance and client documents for the interview / RAG.
    "discovery": {"pdf": 25, "docx": 25, "txt": 25, "md": 25, "csv": 25, "xlsx": 25},
    # Datasets: CSV, Excel or PDF, up to 25 MB each.
    "data": {"csv": 25, "xlsx": 25, "pdf": 25},
    # Screenshots ≤ 10 MB, one recording ≤ 200 MB, supporting files ≤ 10 MB.
    "wmw": {
        "png": 10,
        "jpeg": 10,
        "webp": 10,
        "mp4": 200,
        "webm": 200,
        "pdf": 10,
        "docx": 10,
        "xlsx": 10,
        "csv": 10,
        "txt": 10,
    },
}


# ── Paths ────────────────────────────────────────────────────────────────────


def storage_root() -> Path:
    return Path(get_settings().storage_dir).resolve()


def _scope_dir(project_id: str | None, workflow_id: str | None) -> Path:
    if project_id is not None:
        rel = Path("projects") / project_id
    elif workflow_id is not None:
        rel = Path("workflows") / workflow_id
    else:  # pragma: no cover — guarded by check_scope
        raise AppError("VALIDATION", "A projectId or workflowId is required.")
    return storage_root() / rel


def path_of(row: StoredFile) -> Path:
    """Absolute path of a stored file, refusing anything that escapes STORAGE_DIR."""
    root = storage_root()
    path = (root / row.storage_name).resolve()
    if not path.is_relative_to(root):
        raise NotFoundError("File", row.id)
    return path


# ── Validation ───────────────────────────────────────────────────────────────


def check_scope(project_id: str | None, workflow_id: str | None) -> None:
    if (project_id is None) == (workflow_id is None):
        raise AppError("VALIDATION", "Send exactly one of projectId or workflowId.")
    scope_id = project_id if project_id is not None else workflow_id
    assert scope_id is not None
    if not _SCOPE_ID.match(scope_id):
        raise AppError("VALIDATION", "The projectId or workflowId is not valid.")


def _check_module(owner_module: str) -> dict[str, int]:
    limits = MODULE_LIMITS_MB.get(owner_module)
    if limits is None:
        raise AppError("VALIDATION", "Unknown owner module.", {"allowedModules": list(OWNER_MODULES)})
    return limits


def detect_kind(filename: str | None, content_type: str | None, owner_module: str) -> tuple[str, str]:
    """(kind, normalised MIME) from the extension, cross-checked with the declared MIME type.

    Raises UNSUPPORTED_FILE.
    """
    limits = _check_module(owner_module)
    allowed = sorted(limits)
    suffix = Path(filename or "").suffix.lower()
    kind = next((k for k, spec in KINDS.items() if suffix in spec.extensions), None)
    if kind is None or kind not in limits:
        raise AppError("UNSUPPORTED_FILE", "This file type is not accepted here.", {"allowedKinds": allowed})
    mime = (content_type or "application/octet-stream").split(";")[0].strip().lower()
    if mime not in KINDS[kind].mime_types:
        raise AppError(
            "UNSUPPORTED_FILE",
            "The file type does not match its extension.",
            {"kind": kind, "allowedKinds": allowed},
        )
    return kind, mime


def _check_content(kind: str, head: bytes) -> None:
    spec = KINDS[kind]
    if spec.is_text:
        ok = b"\x00" not in head
    else:
        ok = any(head[offset : offset + len(sig)] == sig for offset, sig in spec.signatures)
    if not ok:
        raise AppError("UNSUPPORTED_FILE", "The file content does not match its type.", {"kind": kind})


def limit_bytes(owner_module: str, kind: str) -> int:
    return min(_check_module(owner_module)[kind] * MB, get_settings().max_upload_bytes)


# ── Save ─────────────────────────────────────────────────────────────────────


def _discard(path: Path) -> None:
    """Best-effort removal of a partial or orphaned file. Never raises: a cleanup failure must not
    hide the error being reported (``missing_ok`` only covers FileNotFoundError; a broken parent
    raises NotADirectoryError on Linux)."""
    try:
        path.unlink(missing_ok=True)
    except OSError:
        log.warning("Could not remove %s", path.name)


def save_stream(
    session: Session,
    stream: BinaryIO,
    *,
    filename: str | None,
    content_type: str | None,
    owner_module: str,
    project_id: str | None = None,
    workflow_id: str | None = None,
) -> StoredFile:
    """Validate, write under a random name and record a ``files`` row. Returns the committed row.

    The caller checks that the project/workflow exists (the router does for projects).
    """
    check_scope(project_id, workflow_id)
    kind, mime = detect_kind(filename, content_type, owner_module)
    max_bytes = limit_bytes(owner_module, kind)

    folder = _scope_dir(project_id, workflow_id)
    file_id = f"fil_{uuid.uuid4().hex[:12]}"
    disk_name = f"{uuid.uuid4().hex}{KINDS[kind].extensions[0]}"
    target = folder / disk_name
    partial = folder / f".{disk_name}.part"

    digest = hashlib.sha256()
    size = 0
    head = b""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with partial.open("wb") as out:
            while chunk := stream.read(CHUNK):
                size += len(chunk)
                if size > max_bytes:
                    raise AppError(
                        "FILE_TOO_LARGE",
                        "The file is larger than allowed.",
                        {"kind": kind, "maxBytes": max_bytes},
                    )
                if len(head) < 64:
                    head += chunk[: 64 - len(head)]
                digest.update(chunk)
                out.write(chunk)
        if size == 0:
            raise AppError("VALIDATION", "The file is empty.")
        _check_content(kind, head)
        partial.replace(target)
    except AppError:
        _discard(partial)
        raise
    except OSError as exc:  # disk full, permissions, volume missing
        _discard(partial)
        log.error("Upload write failed (module=%s): %s", owner_module, exc.__class__.__name__)
        raise AppError("UPLOAD_FAILED", "The file could not be saved. Please try again.") from exc

    row = StoredFile(
        id=file_id,
        project_id=project_id,
        workflow_id=workflow_id,
        owner_module=owner_module,
        kind=kind,
        original_name=Path(filename or disk_name).name[:255],
        mime_type=mime[:120],
        size_bytes=size,
        sha256=digest.hexdigest(),
        storage_name=target.relative_to(storage_root()).as_posix(),
        created_at=utcnow(),
    )
    try:
        session.add(row)
        session.commit()
    except Exception:
        session.rollback()
        _discard(target)
        raise
    session.refresh(row)
    log.info("Stored file %s (module=%s, kind=%s, %d bytes)", row.id, owner_module, kind, size)
    return row


def save(
    session: Session,
    upload: UploadFile,
    *,
    owner_module: str,
    project_id: str | None = None,
    workflow_id: str | None = None,
) -> StoredFile:
    """Store a FastAPI ``UploadFile`` (see ``save_stream``)."""
    return save_stream(
        session,
        upload.file,
        filename=upload.filename,
        content_type=upload.content_type,
        owner_module=owner_module,
        project_id=project_id,
        workflow_id=workflow_id,
    )


# ── Read (server-side only) ──────────────────────────────────────────────────


def get_for_module(session: Session, file_id: str, module: str) -> StoredFile:
    """The row if ``module`` owns it; any other module gets NOT_FOUND (existence is not leaked)."""
    row = session.get(StoredFile, file_id)
    if row is None or row.owner_module != module:
        raise NotFoundError("File", file_id)
    return row


def open_for_module(session: Session, file_id: str, module: str) -> Path:
    """Path to the bytes for server-side reads by the owner module. Never expose it to clients."""
    row = get_for_module(session, file_id, module)
    path = path_of(row)
    if not path.is_file():
        log.error("File %s has a row but no bytes on disk", row.id)
        raise NotFoundError("File", file_id)
    return path


# ── Delete ───────────────────────────────────────────────────────────────────


def _remove_tree(folder: Path) -> None:
    root = storage_root()
    folder = folder.resolve()
    if folder == root or not folder.is_relative_to(root):
        raise ValueError("Refusing to delete outside a scope folder")
    shutil.rmtree(folder, ignore_errors=True)
    if folder.exists():
        log.error("Could not fully delete storage folder %s", folder.relative_to(root).as_posix())


def delete(session: Session, file_id: str) -> None:
    """Delete one file (row + bytes). Used by WMW to drop recordings after extraction."""
    row = session.get(StoredFile, file_id)
    if row is None:
        raise NotFoundError("File", file_id)
    path = path_of(row)
    session.delete(row)
    session.commit()
    _discard(path)
    log.info("Deleted file %s (module=%s)", file_id, row.owner_module)


def delete_for_project(session: Session, project_id: str) -> int:
    """Delete every file of a project: rows (if any survive the FK cascade) and the folder."""
    check_scope(project_id, None)
    result = session.exec(sql_delete(StoredFile).where(col(StoredFile.project_id) == project_id))
    session.commit()
    _remove_tree(_scope_dir(project_id, None))
    count = result.rowcount or 0
    log.info("Deleted files of project %s (%d rows)", project_id, count)
    return count


def delete_for_workflow(session: Session, workflow_id: str) -> int:
    """Delete every file of a Watch Me Work workflow (the wmw module calls this on delete)."""
    check_scope(None, workflow_id)
    result = session.exec(sql_delete(StoredFile).where(col(StoredFile.workflow_id) == workflow_id))
    session.commit()
    _remove_tree(_scope_dir(None, workflow_id))
    count = result.rowcount or 0
    log.info("Deleted files of workflow %s (%d rows)", workflow_id, count)
    return count


def list_for_project(session: Session, project_id: str, module: str) -> list[StoredFile]:
    query = (
        select(StoredFile)
        .where(StoredFile.project_id == project_id, StoredFile.owner_module == module)
        .order_by(col(StoredFile.created_at))
    )
    return list(session.exec(query).all())
