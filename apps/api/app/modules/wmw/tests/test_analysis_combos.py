"""WBS 4.4.1 — all 7 input combinations (mock) and the live LangGraph path with a fake LLM."""

from types import SimpleNamespace

import pytest

from app.modules.wmw import stubs
from app.modules.wmw.agents import analysis
from app.modules.wmw.schemas import TextAnalysis, VisionAnalysis, WorkflowInput

try:
    import langgraph  # noqa: F401

    HAS_LANGGRAPH = True
except ImportError:  # "modules" extra not installed (CI core-only sync)
    HAS_LANGGRAPH = False
needs_langgraph = pytest.mark.skipif(not HAS_LANGGRAPH, reason="langgraph not installed")

TEXT = {
    "description": (
        "Every day an employee receives PDF invoices. "
        "They copy the invoice date, invoice number and total into Excel."
    ),
    "tools": ["Outlook", "Adobe Reader", "Excel"],
}
SHOTS = [
    {"id": f"shot-0{i}", "fileName": f"0{i}.png", "mimeType": "image/png", "sizeBytes": 10, "order": i}
    for i in range(1, 6)
]
VIDEO = {"fileName": "r.mp4", "mimeType": "video/mp4", "sizeBytes": 10, "durationSec": 302}


def make(modes, **extra):
    d = {"workflowId": "wf1", "modes": modes, "privacyAcknowledged": True}
    if "text" in modes:
        d["text"] = TEXT
    if "screenshots" in modes:
        d["screenshots"] = SHOTS
    if "video" in modes:
        d["video"] = VIDEO
    d.update(extra)
    return WorkflowInput.model_validate(d)


@pytest.mark.parametrize(
    "modes,combo",
    [
        (["text"], "C1"),
        (["screenshots"], "C2"),
        (["video"], "C3"),
        (["text", "screenshots"], "C4"),
        (["text", "video"], "C5"),
        (["screenshots", "video"], "C6"),
        (["text", "screenshots", "video"], "C7"),
    ],
)
def test_mock_all_combinations(modes, combo):
    r = analysis.analyze("wf1", make(modes), mode="mock")
    assert r.combination == combo and r.workflow_id == "wf1"
    assert r.status == "analyzed" and len(r.steps) == 6 and all(s.evidence for s in r.steps)
    assert bool(r.conflicts) is (combo == "C7")


def test_enabled_mode_without_content_is_ignored():
    inp = make(["text", "video"], video=None)  # video toggled on but nothing uploaded
    assert analysis.combination(inp)[0] == "C1"


def test_nothing_usable_raises():
    inp = make(["text"], text={"description": "too short", "tools": []})
    with pytest.raises(stubs.AppError) as e:
        analysis.analyze("wf1", inp, mode="mock")
    assert e.value.code == "INSUFFICIENT_DATA"


def test_privacy_must_be_acknowledged():
    with pytest.raises(stubs.AppError):
        analysis.analyze("wf1", make(["text"], privacyAcknowledged=False), mode="mock")


def test_one_screenshot_is_too_thin():
    inp = make(["screenshots"], screenshots=SHOTS[:1])
    assert analysis.analyze("wf1", inp, mode="mock").status == "needs_info"
    described = make(["screenshots"], screenshots=[{**SHOTS[0], "description": "I copy the number here"}])
    assert not analysis.too_thin(described)


# ------------------------------------------------------------------ live graph with a fake LLM


def fake_llm(calls):
    vision = {
        "shot-01": ("Outlook", "Open next invoice PDF attachment"),
        "shot-03": ("Adobe Reader", "Copy invoice number"),
        "shot-04": ("Excel", "Paste invoice number into column B"),
    }

    def llm(schema, prompt, images=(), *, route, effort, module, user=None, **kw):
        calls.append(route)
        assert module == "wmw" and prompt.version_id in {"wmw/analysis.v1", "wmw/vision.v1"}
        if schema is TextAnalysis:
            assert "[span-1]" in user and "Adobe Reader" in user
            return SimpleNamespace(
                output=TextAnalysis.model_validate(
                    {
                        "steps": [
                            {
                                "description": "Copy invoice number",
                                "application": "Adobe Reader",
                                "certainty": "observed",
                                "confidence": 0.8,
                                "evidence": [{"source": "text", "ref": "span-2"}],
                            },
                            {
                                "description": "Copy invoice date",
                                "application": "Adobe Reader",
                                "certainty": "observed",
                                "confidence": 0.8,
                                "evidence": [{"source": "text", "ref": "span-2"}],
                            },
                        ],
                        "clarificationQuestions": ["Which Excel columns?"],
                    }
                )
            )
        ref = user.split("Image ref: ")[1].split("\n")[0]
        app, action = vision.get(ref, ("Excel", f"Look at {ref}"))
        return SimpleNamespace(
            output=VisionAnalysis.model_validate(
                {"ref": ref, "application": app, "likelyAction": action, "confidence": 0.9}
            )
        )

    return llm


@needs_langgraph
def test_live_graph_text_and_screenshots():
    calls: list[str] = []
    inp = make(["text", "screenshots"], screenshots=[SHOTS[0], SHOTS[2], SHOTS[3]])
    r = analysis.analyze("wf1", inp, llm=fake_llm(calls), load_image=lambda _id: b"png", mode="live")
    assert calls == ["analysis_text"] + ["analysis_vision"] * 3
    assert r.origin == "ai" and r.status == "analyzed" and r.combination == "C4"
    descs = [s.description for s in r.steps]
    assert descs[:2] == ["Open next invoice PDF attachment", "Copy invoice number"]
    assert len(descs) == 4 and {"Copy invoice date", "Paste invoice number into column B"} <= set(descs)
    # The text-only step lands right after the step it follows in the text.
    assert descs.index("Copy invoice date") == descs.index("Copy invoice number") + 1
    number = next(s for s in r.steps if s.description == "Copy invoice number")
    assert {e.source for e in number.evidence} == {"screenshots", "text"}, (
        "text evidence merged into the screenshot step"
    )
    assert r.clarification_questions == ["Which Excel columns?"]
    assert [s.order for s in r.steps] == list(range(1, len(r.steps) + 1))


@needs_langgraph
def test_live_graph_insufficient_text():
    def llm(schema, prompt, images=(), **kw):
        return SimpleNamespace(
            output=TextAnalysis.model_validate(
                {"steps": [], "clarificationQuestions": ["What do you do first?"], "insufficient": True}
            )
        )

    r = analysis.analyze("wf1", make(["text"]), llm=llm, mode="live")
    assert r.status == "needs_info" and r.clarification_questions == ["What do you do first?"]
