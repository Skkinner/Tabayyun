"""Last analysis result per workflow (WBS 4.4.3). Owner: Member 4 (feature/watch-me-work).

The analysis page needs more than ``Workflow.steps``: the input combination, repetitions,
conflicts and clarification questions. The latest ``AnalysisResult`` is kept here so the page
can be reopened without running the agent again. The steps the user edits live on the
workflow (PATCH /workflows/{id}); this record keeps what the agent produced.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel

from ..schemas import AnalysisResult
from ..stubs import now_iso


class AnalysisRow(SQLModel, table=True):
    __tablename__ = "wmw_analysis"

    workflow_id: str = Field(primary_key=True)
    data: dict = Field(sa_column=Column(JSON, nullable=False))
    created_at: str


def save(session: Session, result: AnalysisResult) -> None:
    row = session.get(AnalysisRow, result.workflow_id) or AnalysisRow(
        workflow_id=result.workflow_id, data={}, created_at=now_iso()
    )
    row.data = result.dump()
    # Microseconds, so the lab can tell an analysis from a script written in the same second.
    row.created_at = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    session.add(row)
    session.commit()


def get(session: Session, workflow_id: str) -> AnalysisResult | None:
    row = session.get(AnalysisRow, workflow_id)
    return AnalysisResult.model_validate(row.data) if row else None


def delete(session: Session, workflow_id: str) -> None:
    row = session.get(AnalysisRow, workflow_id)
    if row:
        session.delete(row)
        session.commit()
