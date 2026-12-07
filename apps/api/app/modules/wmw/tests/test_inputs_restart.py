"""WBS 4.2.1 / 4.3.2 — new inputs restart the journey; an approved workflow refuses them cleanly.

Regression: saving inputs on a workflow at ``automation_proposed`` (e.g. the seeded invoice
demo) failed with "Cannot move a workflow from automation_proposed to input_ready", after the
inputs had already been stored.
"""

import pytest
from sqlmodel import Session

from app.modules.wmw.services import workflows as wf

from .test_router import new_workflow


def _text(wid: str, text: str) -> dict:
    return {
        "workflowId": wid,
        "modes": ["text"],
        "privacyAcknowledged": True,
        "text": {"description": text, "tools": ["Outlook", "Excel"]},
    }


def _walk(engine, wid: str, *statuses: str) -> None:
    with Session(engine) as s:
        for st in statuses:
            wf.set_status(s, wid, st)


TO_PROPOSED = ("input_ready", "analyzing", "analyzed", "automation_proposed")


@pytest.mark.parametrize("path", [TO_PROPOSED, (*TO_PROPOSED, "testing")])
def test_new_inputs_after_a_proposal_or_test_restart_from_input_ready(client, engine, path):
    wid = new_workflow(client)
    _walk(engine, wid, *path)
    long = "I open each invoice PDF from Outlook and copy the number, date and total into Excel."
    r = client.post(f"/api/workflows/{wid}/inputs", json=_text(wid, long)).json()
    assert r["ok"], r
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "input_ready"


def test_approved_workflow_refuses_new_inputs_and_keeps_the_old_ones(client, engine):
    wid = new_workflow(client)
    first = "I open each invoice PDF from Outlook and copy the number, date and total into Excel."
    assert client.post(f"/api/workflows/{wid}/inputs", json=_text(wid, first)).json()["ok"]
    _walk(engine, wid, "analyzing", "analyzed", "automation_proposed", "testing", "approved")

    r = client.post(f"/api/workflows/{wid}/inputs", json=_text(wid, first + " Changed."))
    body = r.json()
    assert r.status_code == 400 and not body["ok"]
    assert body["error"]["code"] == "VALIDATION" and "approved" in body["error"]["message"]
    assert client.get(f"/api/workflows/{wid}/inputs").json()["data"]["text"]["description"] == first
    assert client.get(f"/api/workflows/{wid}").json()["data"]["status"] == "approved"
