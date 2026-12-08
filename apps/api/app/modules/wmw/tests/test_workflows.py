"""WBS 4.2.1 — workflow CRUD persists; status machine; step edits flagged."""

import pytest
from pydantic import ValidationError

from app.modules.wmw import stubs
from app.modules.wmw.public import get_module_summary
from app.modules.wmw.schemas import NewWorkflowInput, WorkflowPatch, WorkflowStep
from app.modules.wmw.services import workflows as wf

NEW = {
    "name": "  Invoice   data entry ",
    "category": "data_entry",
    "applications": ["Outlook", "excel", "Excel", " "],
    "frequency": {"perDay": 120, "workingDaysPerWeek": 5},
}


def test_create_and_get(session):
    w = wf.create(session, NewWorkflowInput.model_validate(NEW))
    assert w.status == "draft" and w.name == "Invoice data entry"
    assert w.applications == ["Outlook", "excel"]
    assert wf.get(session, w.id) == w
    assert [x.id for x in wf.list_workflows(session)] == [w.id]


def test_validation_rejects_short_name():
    with pytest.raises(ValidationError):
        NewWorkflowInput.model_validate({**NEW, "name": "ab"})


def test_status_transitions(session):
    w = wf.create(session, NewWorkflowInput.model_validate(NEW))
    with pytest.raises(stubs.AppError) as e:
        wf.set_status(session, w.id, "approved")
    assert e.value.code == "VALIDATION" and "input_ready" in e.value.details["allowed"]
    for s in ("input_ready", "analyzing", "analyzed"):
        w = wf.set_status(session, w.id, s)
    assert w.status == "analyzed"
    assert wf.list_workflows(session, "analyzed")[0].id == w.id
    assert wf.list_workflows(session, "draft") == []


def test_update_steps_marks_user_edits(session):
    w = wf.create(session, NewWorkflowInput.model_validate(NEW))
    fixture = stubs.load_fixture("analysis.text.json")["steps"]
    steps = [WorkflowStep.model_validate(s) for s in fixture]
    w = wf.update_steps(session, w.id, steps, by_user=False)
    assert not any(s.edited_by_user for s in w.steps)

    edited = [s.model_copy() for s in w.steps]
    edited[1] = edited[1].model_copy(
        update={"description": "Copy the invoice number (Ctrl+C)", "certainty": "user_confirmed"}
    )
    edited.reverse()  # reorder
    w = wf.update_steps(session, w.id, edited)
    assert [s.order for s in w.steps] == list(range(1, 7))
    changed = [s.id for s in w.steps if s.edited_by_user]
    assert changed == ["step-2"]


def test_duplicate_step_ids_rejected(session):
    w = wf.create(session, NewWorkflowInput.model_validate(NEW))
    s = WorkflowStep.model_validate(stubs.load_fixture("analysis.text.json")["steps"][0])
    with pytest.raises(stubs.AppError):
        wf.update_steps(session, w.id, [s, s])


def test_patch_and_delete(session):
    w = wf.create(session, NewWorkflowInput.model_validate(NEW))
    w = wf.patch(
        session,
        w.id,
        WorkflowPatch.model_validate(
            {"name": "Invoices", "frequency": {"perDay": 100, "workingDaysPerWeek": 6}}
        ),
    )
    assert w.name == "Invoices" and w.frequency.per_day == 100
    wf.delete(session, w.id)
    with pytest.raises(stubs.AppError) as e:
        wf.get(session, w.id)
    assert e.value.code == "NOT_FOUND"


def test_seed_and_summary(session):
    assert wf.seed_demo(session) == 4
    assert wf.seed_demo(session) == 0
    s = get_module_summary(session)
    assert s.module == "wmw" and s.active == 3 and s.pending_reviews == 1
