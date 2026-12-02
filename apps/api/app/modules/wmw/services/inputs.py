"""Workflow inputs (WBS 4.3.2). Owner: Member 4.

Day 1: the WorkflowInput metadata (modes, text, screenshot/video descriptors) is validated
and persisted so analysis can run in MOCK mode. Day 2 adds the multipart upload
(save_inputs(workflow_id, form)) that stores the files through core storage (wmw stub until
release 0.3) and delete_recording(workflow_id) after analysis.
"""

from __future__ import annotations

from sqlalchemy import JSON, Column
from sqlmodel import Field, Session, SQLModel

from ..schemas import WorkflowInput
from ..stubs import AppError, now_iso

MAX_SCREENSHOTS = 20
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_VIDEO_BYTES = 200 * 1024 * 1024
MAX_SUPPORTING_FILES = 5


class WorkflowInputRow(SQLModel, table=True):
    __tablename__ = "wmw_workflow_input"

    workflow_id: str = Field(primary_key=True)
    data: dict = Field(sa_column=Column(JSON, nullable=False))
    updated_at: str


def validate(inp: WorkflowInput) -> None:
    if not inp.modes:
        raise AppError("VALIDATION", "Choose at least one input method.")
    if not inp.privacy_acknowledged:
        raise AppError("VALIDATION", "Acknowledge the privacy notice.")
    shots = inp.screenshots or []
    if len(shots) > MAX_SCREENSHOTS:
        raise AppError("VALIDATION", f"At most {MAX_SCREENSHOTS} screenshots.", {"max": MAX_SCREENSHOTS})
    for s in shots:
        if s.size_bytes > MAX_IMAGE_BYTES:
            raise AppError("FILE_TOO_LARGE", f"{s.file_name} is larger than 10 MB.", {"file": s.file_name})
    if inp.video and inp.video.size_bytes > MAX_VIDEO_BYTES:
        raise AppError(
            "FILE_TOO_LARGE", f"{inp.video.file_name} is larger than 200 MB.", {"file": inp.video.file_name}
        )
    if len(inp.supporting_files or []) > MAX_SUPPORTING_FILES:
        raise AppError("VALIDATION", f"At most {MAX_SUPPORTING_FILES} supporting files.")


def save_metadata(session: Session, inp: WorkflowInput) -> WorkflowInput:
    validate(inp)
    row = session.get(WorkflowInputRow, inp.workflow_id)
    data = inp.model_dump(by_alias=True, exclude_none=True, mode="json")
    if row:
        row.data, row.updated_at = data, now_iso()
    else:
        row = WorkflowInputRow(workflow_id=inp.workflow_id, data=data, updated_at=now_iso())
    session.add(row)
    session.commit()
    return inp


def get(session: Session, workflow_id: str) -> WorkflowInput | None:
    row = session.get(WorkflowInputRow, workflow_id)
    return WorkflowInput.model_validate(row.data) if row else None
