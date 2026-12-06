"""Workflow CRUD service, persisted with SQLModel (WBS 4.2.1).

Owner: Member 4 (feature/watch-me-work).

Until M1's core.db lands (shared release 0.2) the engine/session come from wmw.stubs
(SQLite file); the table definition and the functions here do not change at the swap.
"""

from __future__ import annotations

import json
from collections.abc import Iterable

from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel, select

from .. import stubs
from ..schemas import (
    Frequency,
    NewWorkflowInput,
    Workflow,
    WorkflowPatch,
    WorkflowStatus,
    WorkflowStep,
)
from ..stubs import AppError, new_id, now_iso


class WorkflowRow(SQLModel, table=True):
    __tablename__ = "wmw_workflow"

    id: str = Field(primary_key=True)
    name: str
    category: str
    applications: list = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    frequency: dict = Field(sa_column=Column(JSON, nullable=False))
    steps: list = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    status: str = "draft"
    expected_outcome: str | None = None
    demo: str | None = None
    created_at: str
    updated_at: str


# Allowed status transitions (the UI only offers these; anything else is a 409-style error).
TRANSITIONS: dict[str, set[str]] = {
    "draft": {"input_ready", "rejected"},
    "input_ready": {"analyzing", "draft"},
    "analyzing": {"analyzed", "needs_info", "input_ready"},
    "needs_info": {"input_ready", "analyzing"},
    "analyzed": {"automation_proposed", "not_feasible", "analyzing", "input_ready"},
    # New inputs restart the journey from input_ready, even after a proposal or a test run.
    "automation_proposed": {"testing", "rejected", "analyzed", "input_ready"},
    "testing": {"approved", "rejected", "automation_proposed", "input_ready"},
    "approved": set(),
    "not_feasible": {"input_ready", "analyzed"},
    "rejected": {"input_ready"},
}

# Share of the journey done, used for the workspace progress bar.
PROGRESS: dict[str, int] = {
    "draft": 10,
    "input_ready": 25,
    "analyzing": 35,
    "needs_info": 35,
    "analyzed": 50,
    "automation_proposed": 65,
    "testing": 80,
    "approved": 100,
    "not_feasible": 100,
    "rejected": 100,
}


def _to_model(row: WorkflowRow) -> Workflow:
    return Workflow.model_validate(
        {
            "id": row.id,
            "name": row.name,
            "category": row.category,
            "applications": row.applications,
            "frequency": row.frequency,
            "steps": row.steps,
            "status": row.status,
            "createdAt": row.created_at,
            "updatedAt": row.updated_at,
            "demo": row.demo,
        }
    )


def _get_row(session: Session, workflow_id: str) -> WorkflowRow:
    row = session.get(WorkflowRow, workflow_id)
    if not row:
        raise AppError("NOT_FOUND", f"Workflow {workflow_id} not found", status=404)
    return row


def _clean_apps(apps: Iterable[str]) -> list[str]:
    seen, out = set(), []
    for a in apps:
        a = " ".join(a.split())
        if a and a.casefold() not in seen:
            seen.add(a.casefold())
            out.append(a)
    return out


def create(session: Session, data: NewWorkflowInput) -> Workflow:
    ts = now_iso()
    row = WorkflowRow(
        id=new_id("wf"),
        name=" ".join(data.name.split()),
        category=data.category,
        applications=_clean_apps(data.applications),
        frequency=data.frequency.dump(),
        steps=[],
        status="draft",
        expected_outcome=data.expected_outcome,
        created_at=ts,
        updated_at=ts,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return _to_model(row)


def list_workflows(session: Session, status: WorkflowStatus | None = None) -> list[Workflow]:
    q = select(WorkflowRow)
    if status:
        q = q.where(WorkflowRow.status == status)
    rows = session.exec(q.order_by(WorkflowRow.updated_at.desc())).all()  # type: ignore[attr-defined]
    return [_to_model(r) for r in rows]


def get(session: Session, workflow_id: str) -> Workflow:
    return _to_model(_get_row(session, workflow_id))


def set_status(session: Session, workflow_id: str, status: WorkflowStatus) -> Workflow:
    row = _get_row(session, workflow_id)
    if status != row.status and status not in TRANSITIONS[row.status]:
        raise AppError(
            "VALIDATION",
            f"Cannot move a workflow from {row.status} to {status}",
            {"from": row.status, "to": status, "allowed": sorted(TRANSITIONS[row.status])},
        )
    row.status = status
    row.updated_at = now_iso()
    session.add(row)
    session.commit()
    session.refresh(row)
    return _to_model(row)


def update_steps(
    session: Session, workflow_id: str, steps: list[WorkflowStep], *, by_user: bool = True
) -> Workflow:
    """Replace the step list; renumber order; mark changed steps editedByUser."""
    row = _get_row(session, workflow_id)
    ids = [s.id for s in steps]
    if len(ids) != len(set(ids)):
        raise AppError("VALIDATION", "Step ids must be unique")
    before = {s["id"]: s for s in row.steps}
    out = []
    for i, s in enumerate(steps, start=1):
        d = s.dump()
        d["order"] = i
        if by_user:
            old = before.get(s.id)
            comparable = {k: v for k, v in d.items() if k not in ("order", "editedByUser")}
            old_cmp = {k: v for k, v in (old or {}).items() if k not in ("order", "editedByUser")}
            if old is None or comparable != old_cmp:
                d["editedByUser"] = True
        out.append(d)
    row.steps = json.loads(json.dumps(out))  # new list object so SQLAlchemy sees the change
    row.updated_at = now_iso()
    session.add(row)
    session.commit()
    session.refresh(row)
    return _to_model(row)


def patch(session: Session, workflow_id: str, data: WorkflowPatch) -> Workflow:
    row = _get_row(session, workflow_id)
    if data.name is not None:
        row.name = " ".join(data.name.split())
    if data.category is not None:
        row.category = data.category
    if data.applications is not None:
        row.applications = _clean_apps(data.applications)
    if data.frequency is not None:
        row.frequency = Frequency.model_validate(data.frequency).dump()
    row.updated_at = now_iso()
    session.add(row)
    session.commit()
    if data.steps is not None:
        update_steps(session, workflow_id, data.steps)
    if data.status is not None:
        set_status(session, workflow_id, data.status)
    return get(session, workflow_id)


def delete(session: Session, workflow_id: str) -> None:
    row = _get_row(session, workflow_id)
    session.delete(row)
    session.commit()
    stubs.delete_for_workflow(workflow_id)  # inputs and recordings go with the workflow


def seed_demo(session: Session) -> int:
    """Insert the Demo B + 3 sample workflows if the table is empty. Returns rows added."""
    if session.exec(select(WorkflowRow)).first():
        return 0
    added = 0
    for w in stubs.load_fixture("workflows.json"):
        m = Workflow.model_validate(w)
        session.add(
            WorkflowRow(
                id=m.id,
                name=m.name,
                category=m.category,
                applications=m.applications,
                frequency=m.frequency.dump(),
                steps=[s.dump() for s in m.steps],
                status=m.status,
                demo=m.demo,
                created_at=m.created_at,
                updated_at=m.updated_at,
            )
        )
        added += 1
    session.commit()
    return added


def counts(session: Session) -> dict[str, int]:
    rows = session.exec(select(WorkflowRow.status)).all()
    out: dict[str, int] = {}
    for s in rows:
        out[s] = out.get(s, 0) + 1
    return out
