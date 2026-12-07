"""WBS 4.1.1/4.1.2 — every fixture validates against the Pydantic mirror, and the frontend
mocks are byte-identical copies of the backend fixtures."""

import json
from pathlib import Path

import pytest

from app.modules.wmw.schemas import (
    AnalysisResult,
    AutomationOpportunity,
    AutomationScript,
    AutomationTestResult,
    ModuleSummary,
    Workflow,
    WorkflowStep,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
WEB_MOCKS = Path(__file__).resolve().parents[5] / "web" / "src" / "features" / "watch-me-work" / "mocks"
COMBOS = ["text", "screens", "video", "text-screens", "text-video", "screens-video", "all"]


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("combo", COMBOS + ["insufficient"])
def test_analysis_fixtures_valid(combo):
    r = AnalysisResult.model_validate(load(f"analysis.{combo}.json"))
    assert r.origin == "simulated"
    if combo == "insufficient":
        assert r.status == "needs_info" and not r.steps and r.clarification_questions
    else:
        assert r.status == "analyzed" and len(r.steps) == 6
        assert all(s.evidence for s in r.steps), "every step has evidence"


def test_combination_ids_and_specifics():
    ids = [load(f"analysis.{c}.json")["combination"] for c in COMBOS]
    assert ids == ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
    assert load("analysis.all.json")["conflicts"], "C7 carries the conflict warning"
    for c in ("video", "text-video", "screens-video", "all"):
        rep = load(f"analysis.{c}.json")["repetitions"][0]
        assert (rep["loopLength"], rep["repeatCount"]) == (6, 11)
    # Screenshot-only: no screenshot shows the date or the closing step.
    certs = [s["certainty"] for s in load("analysis.screens.json")["steps"]]
    assert certs[3] == certs[5] == "inferred"


def test_other_fixtures_valid():
    for w in load("workflows.json"):
        Workflow.model_validate(w)
    AutomationOpportunity.model_validate(load("opportunity.demo_b.json"))
    AutomationScript.model_validate(load("script.demo_b.json"))
    assert AutomationTestResult.model_validate(load("test-run.failed.json")).status == "failed"
    assert AutomationTestResult.model_validate(load("test-run.passed.json")).status == "passed"
    ModuleSummary.model_validate(load("summary.json"))


def test_camel_case_round_trip():
    raw = load("analysis.all.json")["steps"][0]
    step = WorkflowStep.model_validate(raw)
    assert step.estimated_seconds == raw["estimatedSeconds"]
    assert step.dump() == raw


def test_web_mocks_match_backend_fixtures():
    names = sorted(p.name for p in FIXTURES.glob("*.json"))
    assert names, "no fixtures found"
    for n in names:
        assert (WEB_MOCKS / n).read_bytes() == (FIXTURES / n).read_bytes(), (
            f"{n} out of sync: run build_fixtures.py"
        )
