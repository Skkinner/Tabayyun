# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/routers/files.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.3 File storage and upload endpoint (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Implemented — WBS 1.2.3 (Thu 3 Dec, ahead of the Day 5 slot; see Q04)
#
# Purpose: POST /api/files (multipart) and server-side file metadata endpoints backed by
#   core/storage.py. Files are never served publicly.
#
# Responsibilities:
#   - Upload with type/size validation → file id + metadata.
#   - No public download route; modules read files server-side.
#
# Implementation Steps:
#   1. Define the multipart endpoint.
#   2. Call storage.save.
#   3. pytest validation + delete cascade.
#
# Required Technologies:
#   - Python 3.12 (uv)
#   - FastAPI
#   - Pydantic v2
#
# Expected Interfaces:
#   - POST /api/files → { id, name, kind, sizeBytes }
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
#   - Zero-byte file → VALIDATION.
#   - Wrong MIME vs extension → UNSUPPORTED_FILE.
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

"""Upload endpoint and owner-only metadata reads, backed by core/storage.py.

There is deliberately no download route and STORAGE_DIR is never mounted as static files: modules
read the bytes server-side with ``storage.open_for_module``. Files are deleted with their project
(``DELETE /api/projects/{id}``) or by their module through ``storage.delete``.
"""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, File, Form, Query, Request, UploadFile, status
from sqlmodel import Session

from app.core import storage
from app.core.db import ProjectRow, StoredFile, get_session, to_iso
from app.core.errors import NotFoundError, get_request_id
from app.schemas.common import ApiError, ApiSuccess, CamelModel

router = APIRouter(prefix="/api/files", tags=["files"])

SessionDep = Annotated[Session, Depends(get_session)]


class UploadedFile(CamelModel):
    """POST /api/files response: { id, name, kind, sizeBytes }."""

    id: str
    name: str
    kind: str
    size_bytes: int


class StoredFileInfo(UploadedFile):
    """Metadata for the owner module (never the bytes or the storage path)."""

    owner_module: storage.OwnerModule
    mime_type: str
    project_id: str | None = None
    workflow_id: str | None = None
    created_at: str


def _uploaded(row: StoredFile) -> UploadedFile:
    return UploadedFile(id=row.id, name=row.original_name, kind=row.kind, size_bytes=row.size_bytes)


def _info(row: StoredFile) -> StoredFileInfo:
    return StoredFileInfo(
        id=row.id,
        name=row.original_name,
        kind=row.kind,
        size_bytes=row.size_bytes,
        owner_module=row.owner_module,  # type: ignore[arg-type]
        mime_type=row.mime_type,
        project_id=row.project_id,
        workflow_id=row.workflow_id,
        created_at=to_iso(row.created_at),
    )


def _err(*codes: tuple[int, str]) -> dict[int | str, dict[str, Any]]:
    return {code: {"model": ApiError, "description": name} for code, name in codes}


@router.post(
    "",
    response_model=ApiSuccess[UploadedFile],
    status_code=status.HTTP_201_CREATED,
    responses=_err(
        (400, "UPLOAD_FAILED"),
        (404, "NOT_FOUND"),
        (413, "FILE_TOO_LARGE"),
        (415, "UNSUPPORTED_FILE"),
        (422, "VALIDATION"),
    ),
)
def upload_file(
    request: Request,
    session: SessionDep,
    file: Annotated[UploadFile, File()],
    module: Annotated[storage.OwnerModule, Form()],
    project_id: Annotated[str | None, Form(alias="projectId")] = None,
    workflow_id: Annotated[str | None, Form(alias="workflowId")] = None,
) -> ApiSuccess[UploadedFile]:
    """Multipart upload owned by one module, scoped to a project or a Watch Me Work workflow.

    Type and size are validated per module (see core/storage.py); the stored name is random.
    """
    storage.check_scope(project_id, workflow_id)
    if project_id is not None and session.get(ProjectRow, project_id) is None:
        raise NotFoundError("Project", project_id)
    row = storage.save(session, file, owner_module=module, project_id=project_id, workflow_id=workflow_id)
    return ApiSuccess[UploadedFile](data=_uploaded(row), origin="user", request_id=get_request_id(request))


@router.get(
    "/{file_id}",
    response_model=ApiSuccess[StoredFileInfo],
    response_model_exclude_none=True,
    responses=_err((404, "NOT_FOUND"), (422, "VALIDATION")),
)
def get_file_info(
    request: Request,
    file_id: str,
    session: SessionDep,
    module: Annotated[storage.OwnerModule, Query()],
) -> ApiSuccess[StoredFileInfo]:
    """Metadata for the owner module only; another module gets NOT_FOUND. No bytes are served."""
    row = storage.get_for_module(session, file_id, module)
    return ApiSuccess[StoredFileInfo](data=_info(row), origin="user", request_id=get_request_id(request))
