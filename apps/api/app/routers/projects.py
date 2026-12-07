# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/routers/projects.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.1 (Day 2)
#
# Purpose: Projects API: GET/POST /api/projects, PATCH/DELETE /api/projects/{id} (rename, archive,
#   status/stage updates), wrapped in the ApiResponse envelope.
#
# Responsibilities:
#   - List (archived hidden unless requested), create (status interviewing when created from
#     /projects/new), patch, delete with cascade (files, events, approvals, module data).
#   - GET /api/projects/{id} for resume (currentStage).
#
# Implementation Steps:
#   1. Define the router with response models.
#   2. Implement CRUD on core/db.
#   3. Map not-found to NOT_FOUND.
#   4. pytest CRUD and errors.
#
# Required Technologies:
#   - Python 3.12 (uv)
#   - FastAPI
#   - Pydantic v2
#   - SQLModel
#
# Expected Interfaces:
#   - GET /api/projects
#   - POST /api/projects
#   - GET /api/projects/{id}
#   - PATCH /api/projects/{id}
#   - DELETE /api/projects/{id}
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Concurrent stage updates from modules (last write wins; modules update only their stages).
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Projects API (contracts/project.ts) wrapped in the ApiResponse envelope.

Archive is a status ("archived") that remembers the previous status, so restore puts the project
back where it was. Modules update only their own stages via PATCH (stages merge; last write wins).
"""

import uuid
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query, Request, status
from pydantic import field_validator
from sqlmodel import Session, col, select

from app.core import storage
from app.core.db import ProjectRow, get_session, to_iso, utcnow
from app.core.errors import AppError, NotFoundError, get_request_id
from app.schemas.common import (
    ApiError,
    ApiSuccess,
    CamelModel,
    DiscoveryStage,
    NewProjectInput,
    Project,
    ProjectStatus,
    StageState,
)

router = APIRouter(prefix="/api/projects", tags=["projects"])

SessionDep = Annotated[Session, Depends(get_session)]

STAGES: tuple[DiscoveryStage, ...] = (
    "interview",
    "problem",
    "data",
    "quality",
    "cleaning",
    "integration",
    "feasibility",
    "report",
)
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": ApiError, "description": "NOT_FOUND"}}
INVALID: dict[int | str, dict[str, Any]] = {422: {"model": ApiError, "description": "VALIDATION"}}

_REQUIRED_TEXT = ("name", "organization", "industry", "initial_problem", "desired_outcome")


def _clean_required(value: str | None) -> str:
    if value is None:
        raise ValueError("must not be null")
    value = value.strip()
    if not value:
        raise ValueError("must not be blank")
    return value


class ProjectCreate(NewProjectInput):
    """NewProjectInput plus the server-side check that required text is not blank."""

    @field_validator(*_REQUIRED_TEXT)
    @classmethod
    def _not_blank(cls, value: str) -> str:
        return _clean_required(value)


class ProjectPatch(CamelModel):
    """Partial update: rename, edit details, status and stage changes. ``stages`` merges into the
    stored map, so a module can update only its own stages."""

    name: str | None = None
    organization: str | None = None
    industry: str | None = None
    initial_problem: str | None = None
    desired_outcome: str | None = None
    notes: str | None = None
    status: ProjectStatus | None = None
    current_stage: DiscoveryStage | None = None
    stages: dict[DiscoveryStage, StageState] | None = None
    # Set right after create by the "Demo A" / "Demo C" buttons on /projects/new.
    demo: Literal["A", "C"] | None = None

    # Only notes and demo may be cleared with null; every other field is required on Project.
    @field_validator(*_REQUIRED_TEXT)
    @classmethod
    def _not_blank(cls, value: str | None) -> str:
        return _clean_required(value)

    @field_validator("status", "current_stage", "stages")
    @classmethod
    def _not_null(cls, value: Any) -> Any:
        if value is None:
            raise ValueError("must not be null")
        return value


def to_contract(row: ProjectRow) -> Project:
    return Project.model_validate(
        {
            "id": row.id,
            "name": row.name,
            "organization": row.organization,
            "industry": row.industry,
            "initial_problem": row.initial_problem,
            "desired_outcome": row.desired_outcome,
            "notes": row.notes,
            "status": row.status,
            "current_stage": row.current_stage,
            "stages": row.stages,
            "created_at": to_iso(row.created_at),
            "updated_at": to_iso(row.updated_at),
            "demo": row.demo,
        }
    )


def _ok[T](request: Request, data: T) -> ApiSuccess[T]:
    return ApiSuccess[T](data=data, origin="user", request_id=get_request_id(request))


def _load(session: Session, project_id: str) -> ProjectRow:
    row = session.get(ProjectRow, project_id)
    if row is None:
        raise NotFoundError("Project", project_id)
    return row


def _set_status(row: ProjectRow, new_status: str) -> None:
    if new_status == row.status:
        return
    row.status_before_archive = row.status if new_status == "archived" else None
    row.status = new_status


def _save(session: Session, row: ProjectRow) -> ProjectRow:
    row.updated_at = utcnow()
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


@router.get("", response_model=ApiSuccess[list[Project]], response_model_exclude_none=True)
def list_projects(
    request: Request,
    session: SessionDep,
    include_archived: Annotated[bool, Query(alias="includeArchived")] = False,
) -> ApiSuccess[list[Project]]:
    """All projects, most recently updated first. Archived ones only with includeArchived=true."""
    query = select(ProjectRow).order_by(col(ProjectRow.updated_at).desc())
    if not include_archived:
        query = query.where(ProjectRow.status != "archived")
    return _ok(request, [to_contract(row) for row in session.exec(query).all()])


@router.post(
    "",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    status_code=status.HTTP_201_CREATED,
    responses=INVALID,
)
def create_project(request: Request, body: ProjectCreate, session: SessionDep) -> ApiSuccess[Project]:
    """Create from /projects/new: status interviewing, interview stage in progress."""
    stages = dict.fromkeys(STAGES, "not_started")
    stages["interview"] = "in_progress"
    now = utcnow()
    row = ProjectRow(
        id=f"prj_{uuid.uuid4().hex[:12]}",
        name=body.name,
        organization=body.organization,
        industry=body.industry,
        initial_problem=body.initial_problem,
        desired_outcome=body.desired_outcome,
        notes=body.notes,
        status="interviewing",
        current_stage="interview",
        stages=stages,
        created_at=now,
        updated_at=now,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return _ok(request, to_contract(row))


@router.get(
    "/{project_id}",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    responses=NOT_FOUND,
)
def get_project(request: Request, project_id: str, session: SessionDep) -> ApiSuccess[Project]:
    """One project, used to resume at currentStage."""
    return _ok(request, to_contract(_load(session, project_id)))


@router.patch(
    "/{project_id}",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    responses={**NOT_FOUND, **INVALID},
)
def update_project(
    request: Request, project_id: str, body: ProjectPatch, session: SessionDep
) -> ApiSuccess[Project]:
    """Rename, edit details, change status or stages. Only the fields sent change."""
    changes = body.model_dump(exclude_unset=True)
    if not changes:
        raise AppError("VALIDATION", "Nothing to update.")
    row = _load(session, project_id)
    for field in (*_REQUIRED_TEXT, "notes", "current_stage", "demo"):
        if field in changes:
            setattr(row, field, changes[field])
    if "stages" in changes:
        # Reassign rather than mutate so SQLAlchemy sees the JSON column change.
        row.stages = {**row.stages, **changes["stages"]}
    if "status" in changes:
        _set_status(row, changes["status"])
    return _ok(request, to_contract(_save(session, row)))


@router.post(
    "/{project_id}/archive",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    responses=NOT_FOUND,
)
def archive_project(request: Request, project_id: str, session: SessionDep) -> ApiSuccess[Project]:
    """Hide from the default list; restore brings it back with its previous status."""
    row = _load(session, project_id)
    if row.status != "archived":
        _set_status(row, "archived")
        row = _save(session, row)
    return _ok(request, to_contract(row))


@router.post(
    "/{project_id}/restore",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    responses=NOT_FOUND,
)
def restore_project(request: Request, project_id: str, session: SessionDep) -> ApiSuccess[Project]:
    """Undo archive. A project that is not archived is returned unchanged."""
    row = _load(session, project_id)
    if row.status == "archived":
        _set_status(row, row.status_before_archive or "draft")
        row = _save(session, row)
    return _ok(request, to_contract(row))


@router.delete(
    "/{project_id}",
    response_model=ApiSuccess[Project],
    response_model_exclude_none=True,
    responses=NOT_FOUND,
)
def delete_project(request: Request, project_id: str, session: SessionDep) -> ApiSuccess[Project]:
    """Delete for good and return the removed project. Tables that reference projects (files,
    events, approvals, module data) declare ON DELETE CASCADE foreign keys; the project's folder on
    the storage volume is removed after the commit."""
    row = _load(session, project_id)
    snapshot = to_contract(row)
    session.delete(row)
    session.commit()
    storage.delete_for_project(session, project_id)
    return _ok(request, snapshot)
