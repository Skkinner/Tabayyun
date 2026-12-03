"""Automation lab state and the approval decision (WBS 4.6.2). Owner: Member 4.

The lab page needs, in one call: the latest script for the workflow, its last test run, the
sample files the run will use, and the decision if one was made. Approving needs a passed run
on that exact script; the decision is kept here so the results page can show the history.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field as PydField
from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel, select

from .. import stubs
from ..schemas import AutomationScript, AutomationTestResult, CamelModel
from . import inputs as inputs_service
from . import scripts as scripts_service
from . import workflows as wf

Decision = Literal["approved", "rejected"]


class ApprovalRow(SQLModel, table=True):
    __tablename__ = "wmw_approval"

    id: str = Field(primary_key=True)
    workflow_id: str = Field(index=True)
    script_id: str
    decision: str
    note: str | None = None
    run: dict | None = Field(default=None, sa_column=Column(JSON, nullable=True))
    decided_at: str


class SampleSet(CamelModel):
    source: Literal["uploaded", "demo", "none"]
    inputs: list[str]
    expected: str | None = None


class ApprovalRecord(CamelModel):
    id: str
    script_id: str
    decision: Decision
    note: str | None = None
    decided_at: str


class LabState(CamelModel):
    script: AutomationScript | None = None
    last_run: AutomationTestResult | None = None
    samples: SampleSet
    history: list[ApprovalRecord] = []


class DecisionInput(CamelModel):
    decision: Decision
    note: str | None = PydField(default=None, max_length=1000)


def latest_row(session: Session, workflow_id: str) -> scripts_service.ScriptRow | None:
    rows = session.exec(
        select(scripts_service.ScriptRow).where(scripts_service.ScriptRow.workflow_id == workflow_id)
    ).all()
    return max(rows, key=lambda r: (r.created_at, r.version), default=None)


def samples(session: Session, workflow_id: str) -> SampleSet:
    supporting = sorted(inputs_service.files_of(session, workflow_id).get("supporting", {}))
    if supporting:
        expected = next((n for n in supporting if scripts_service._is_expected(n)), None)
        return SampleSet(
            source="uploaded", inputs=[n for n in supporting if n != expected], expected=expected
        )
    names = scripts_service.sample_names(session, workflow_id)
    if names:
        return SampleSet(source="demo", inputs=names, expected="expected.xlsx")
    return SampleSet(source="none", inputs=[])


def history(session: Session, workflow_id: str) -> list[ApprovalRecord]:
    rows = session.exec(select(ApprovalRow).where(ApprovalRow.workflow_id == workflow_id)).all()
    return [
        ApprovalRecord(
            id=r.id, script_id=r.script_id, decision=r.decision, note=r.note, decided_at=r.decided_at
        )  # type: ignore[arg-type]
        for r in sorted(rows, key=lambda r: r.decided_at)
    ]


def state(session: Session, workflow_id: str) -> LabState:
    wf.get(session, workflow_id)  # NOT_FOUND for unknown workflows
    row = latest_row(session, workflow_id)
    return LabState(
        script=AutomationScript.model_validate(row.data) if row else None,
        last_run=AutomationTestResult.model_validate(row.last_run) if row and row.last_run else None,
        samples=samples(session, workflow_id),
        history=history(session, workflow_id),
    )


def mark_testing(session: Session, workflow_id: str) -> None:
    if wf.get(session, workflow_id).status == "automation_proposed":
        wf.set_status(session, workflow_id, "testing")


def record_run(session: Session, script_id: str, result: AutomationTestResult) -> None:
    scripts_service._record_run(session, script_id, result)


def decide(session: Session, script_id: str, body: DecisionInput) -> ApprovalRecord:
    row = scripts_service.get_row(session, script_id)
    latest = latest_row(session, row.workflow_id)
    if latest is None or latest.id != script_id:
        raise stubs.AppError("VALIDATION", "Only the latest script version can be approved or rejected.")
    run = row.last_run
    if body.decision == "approved" and (not run or run.get("status") != "passed"):
        raise stubs.AppError("VALIDATION", "Run the test and get a passing result before approving.")
    status = wf.get(session, row.workflow_id).status
    if status == "automation_proposed":
        wf.set_status(session, row.workflow_id, "testing")
    wf.set_status(session, row.workflow_id, body.decision)
    rec = ApprovalRow(
        id=stubs.new_id("apr"),
        workflow_id=row.workflow_id,
        script_id=script_id,
        decision=body.decision,
        note=body.note,
        run=run,
        decided_at=stubs.now_iso(),
    )
    session.add(rec)
    session.commit()
    stubs.emit(
        {
            "agent": "automation",
            "scope": {"workflowId": row.workflow_id, "scriptId": script_id},
            "action": f"Automation {body.decision} by the user (script v{row.version})",
            "status": "succeeded",
        }
    )
    return ApprovalRecord(
        id=rec.id, script_id=script_id, decision=body.decision, note=body.note, decided_at=rec.decided_at
    )


def delete_for_workflow(session: Session, workflow_id: str) -> None:
    for model in (ApprovalRow, scripts_service.ScriptRow):
        for r in session.exec(select(model).where(model.workflow_id == workflow_id)).all():
            session.delete(r)
    session.commit()
