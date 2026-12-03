import json
from pathlib import Path

import pytest
from sqlmodel import create_engine

from app.modules.discovery import core_bridge
from app.modules.discovery.schemas import (
    DiagnosticReport,
    FeasibilityResult,
    InterviewMessage,
    InterviewSummary,
    InterviewTurn,
    ModuleSummary,
    ProblemStatement,
    ProjectContext,
)
from app.modules.discovery.sync_fixtures import WEB_FIXTURES_DIR, record_demo

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def load(name):
    with open(FIXTURES / name, encoding="utf-8") as file:
        return json.load(file)


def test_projects_fixture_is_valid():
    for project in load("projects.json"):
        ProjectContext.model_validate(project)


@pytest.mark.parametrize(
    "name", ["feasibility.go.json", "feasibility.no_go.json", "feasibility.needs_more_data.json"]
)
def test_feasibility_fixtures_are_valid(name):
    data = FeasibilityResult.model_validate(load(name))
    assert len(data.criteria) == 6
    for criterion in data.criteria:
        assert criterion.note != ""
    assert data.rule_alternative != ""


def test_feasibility_fixtures_cover_all_decisions():
    decisions = []
    for name in ["feasibility.go.json", "feasibility.no_go.json", "feasibility.needs_more_data.json"]:
        decisions.append(load(name)["decision"])
    assert sorted(decisions) == ["go", "needs_more_data", "no_go"]


@pytest.mark.parametrize("name", ["report.en.json", "report.ar.json", "report.demo_c.en.json"])
def test_report_fixtures_are_valid(name):
    report = DiagnosticReport.model_validate(load(name))
    assert len(report.sections) == 11


@pytest.mark.parametrize(
    "name",
    [
        "interview.demo_a.json",
        "interview.demo_a.ar.json",
        "interview.demo_c.json",
        "interview.demo_c.ar.json",
    ],
)
def test_interview_fixtures_are_valid(name):
    data = load(name)
    for message in data["messages"]:
        InterviewMessage.model_validate(message)
    ProblemStatement.model_validate(data["problem"])
    assert data["finished"] is True
    assert data["progress"]["userTurns"] <= 8


def test_problem_and_summary_fixtures_are_valid():
    ProblemStatement.model_validate(load("problem.demo_a.json"))
    ProblemStatement.model_validate(load("problem.demo_c.json"))
    ModuleSummary.model_validate(load("summary.json"))


def test_recorded_llm_responses_are_valid():
    for item in load("llm/interview.json")["responses"]:
        InterviewTurn.model_validate(item)
    for item in load("llm/interview_summary.json")["responses"]:
        InterviewSummary.model_validate(item)


@pytest.mark.parametrize("demo,locale", [("A", "en"), ("A", "ar"), ("C", "en"), ("C", "ar")])
def test_scripted_engine_reproduces_fixture(demo, locale, tmp_path):
    core_bridge.use_engine(create_engine("sqlite:///" + str(tmp_path / "replay.db")))
    fresh = record_demo(demo, locale)
    suffix = ".json" if locale == "en" else ".ar.json"
    saved = load("interview.demo_" + demo.lower() + suffix)
    assert len(fresh["messages"]) == len(saved["messages"])
    for index in range(len(saved["messages"])):
        assert fresh["messages"][index]["text"] == saved["messages"][index]["text"]
        assert fresh["messages"][index]["kind"] == saved["messages"][index]["kind"]
        assert fresh["messages"][index]["fieldsUpdated"] == saved["messages"][index]["fieldsUpdated"]
    for key in ["businessObjective", "targetVariable", "potentialAiTask", "constraints", "successCriteria"]:
        assert fresh["problem"][key] == saved["problem"][key]


def test_web_copies_match_api_fixtures():
    if not WEB_FIXTURES_DIR.exists():
        pytest.skip("web app not in this checkout")
    for path in FIXTURES.glob("*.json"):
        web_path = WEB_FIXTURES_DIR / path.name
        assert web_path.exists(), (
            path.name + " missing in web mocks; run python -m app.modules.discovery.sync_fixtures --copy-only"
        )
        api_data = json.loads(path.read_text(encoding="utf-8"))
        web_data = json.loads(web_path.read_text(encoding="utf-8"))
        assert web_data == api_data, path.name + " differs"
