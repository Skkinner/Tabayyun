"""WBS 4.8.1 — screenshot annotations: validated on input and passed to the vision prompt."""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.modules.wmw.agents import analysis
from app.modules.wmw.schemas import Annotation, VisionAnalysis, WorkflowInput
from app.modules.wmw.services.inputs import ScreenshotMeta

from .test_analysis_combos import SHOTS, needs_langgraph

BOX = {"x": 0.1, "y": 0.2, "w": 0.3, "h": 0.1, "note": "Invoice number is copied from here"}


def test_annotation_text_gives_position_and_note():
    text = analysis.annotation_text(
        [Annotation.model_validate(BOX), Annotation(x=0.5, y=0.5, w=0.9, h=0.9, note=" x ")]
    )
    assert text == (
        '[1] box from 10% to 40% across and 20% to 30% down the image: "Invoice number is copied from here"; '
        '[2] box from 50% to 100% across and 50% to 100% down the image: "x"'
    )
    assert analysis.annotation_text(None) == "—" and analysis.annotation_text([]) == "—"


@pytest.mark.parametrize(
    "bad",
    [
        {**BOX, "x": -0.1},
        {**BOX, "y": 1.5},
        {**BOX, "w": 0},
        {**BOX, "note": ""},
        {**BOX, "note": "x" * 301},
    ],
)
def test_invalid_boxes_rejected(bad):
    with pytest.raises(ValidationError):
        Annotation.model_validate(bad)


def test_at_most_ten_boxes_per_screenshot():
    ScreenshotMeta.model_validate({"annotations": [BOX] * 10})
    with pytest.raises(ValidationError):
        ScreenshotMeta.model_validate({"annotations": [BOX] * 11})
    shot = {**SHOTS[0], "annotations": [BOX] * 11}
    with pytest.raises(ValidationError):
        WorkflowInput.model_validate(
            {
                "workflowId": "wf1",
                "modes": ["screenshots"],
                "privacyAcknowledged": True,
                "screenshots": [shot],
            }
        )


@needs_langgraph
def test_annotations_reach_the_vision_prompt():
    seen: dict[str, str] = {}

    def llm(schema, prompt, images=(), *, route, user=None, **kw):
        ref = user.split("Image ref: ")[1].split("\n")[0]
        seen[ref] = user
        return SimpleNamespace(
            output=VisionAnalysis.model_validate(
                {"ref": ref, "application": "Excel", "likelyAction": f"Look at {ref}", "confidence": 0.9}
            )
        )

    inp = WorkflowInput.model_validate(
        {
            "workflowId": "wf1",
            "modes": ["screenshots"],
            "privacyAcknowledged": True,
            "screenshots": [{**SHOTS[0], "annotations": [BOX]}, SHOTS[1]],
        }
    )
    analysis.analyze("wf1", inp, llm=llm, load_image=lambda _id: b"png", detect=None, mode="live")
    assert (
        'User annotations: [1] box from 10% to 40% across and 20% to 30% down the image: "Invoice number'
        in (seen["shot-01"])
    )
    assert "User annotations: —" in seen["shot-02"]


def test_upload_keeps_annotations(client):
    from .test_router import new_workflow

    wid = new_workflow(client)
    meta = {
        "modes": ["screenshots"],
        "privacyAcknowledged": True,
        "screenshots": [{"description": "Excel", "annotations": [BOX]}],
        "keepSupportingFiles": [],
    }
    import json

    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
    r = client.post(
        f"/api/workflows/{wid}/inputs",
        data={"meta": json.dumps(meta)},
        files=[("screenshots", ("a.png", png, "image/png"))],
    ).json()
    assert r["ok"], r
    assert r["data"]["screenshots"][0]["annotations"] == [BOX]
    saved = client.get(f"/api/workflows/{wid}/inputs").json()["data"]
    assert saved["screenshots"][0]["annotations"] == [BOX]
