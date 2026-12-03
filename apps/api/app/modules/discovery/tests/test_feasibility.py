import json
from pathlib import Path

import pandas as pd
import pytest

from app.modules.discovery import core_bridge, data_bridge, demo_data, repository, stubs
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.schemas import FeasibilityResult
from app.modules.discovery.services import data_profile, feasibility

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"
KEYS = [
    "data_available",
    "target_defined",
    "history_sufficient",
    "features_relevant",
    "business_fit",
    "rule_alternative",
]


def approved_project(demo, project_id=None, problem_changes=None):
    problem = json.loads((FIXTURES / ("problem.demo_" + demo.lower() + ".json")).read_text(encoding="utf-8"))
    projects = json.loads((FIXTURES / "projects.json").read_text(encoding="utf-8"))
    project = [item for item in projects if item.get("demo") == demo][0]
    if project_id:
        project = dict(project, id=project_id)
        problem["projectId"] = project_id
        problem["id"] = "prob_" + project_id
    stubs.save_project(project)
    problem.update(problem_changes or {})
    problem["status"] = "approved"
    problem["approvedAt"] = "2026-12-02T08:00:00Z"
    repository.save_problem_row(problem, "2026-12-02T08:00:00Z")
    return project["id"]


def use_frame(monkeypatch, frame, source):
    def loader(project_id, demo=None):
        return data_bridge.LoadedDataset(frame, source, demo_data.DEMO_C_FILE)

    monkeypatch.setattr(feasibility.data_bridge, "load_dataset", loader)


def criteria_of(result):
    return {item["key"]: item for item in result["criteria"]}


def check_every_criterion_has_a_note(result):
    criteria = criteria_of(result)
    assert list(criteria) == KEYS
    for key in KEYS:
        assert criteria[key]["note"].strip()
    FeasibilityResult.model_validate(result)


def test_demo_a_is_go_with_measured_models():
    project_id = approved_project("A")
    result = feasibility.assess(project_id)
    check_every_criterion_has_a_note(result)
    assert result["decision"] == "go"
    assert result["suggestedTask"] == "forecasting"
    criteria = criteria_of(result)
    assert criteria["target_defined"]["status"] == "pass" and "er_visits" in criteria["target_defined"]["note"]
    assert criteria["rule_alternative"]["status"] == "warn"
    models = [item["model"] for item in result["evaluations"] if item["metric"] == "MAE"]
    assert models[0] == "naive_seasonal" and len(models) >= 3
    assert all(item["illustrative"] is False for item in result["evaluations"])
    assert "naive seasonal" in result["recommendedBaseline"]
    assert result["origin"] == "simulated"
    assert any("not staffing" in item for item in result["limitations"])
    assert any("stand-in" in item for item in result["limitations"])


def test_demo_c_is_no_go_because_a_rule_explains_the_delays():
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    check_every_criterion_has_a_note(result)
    assert result["decision"] == "no_go"
    assert result["suggestedTask"] == "rule_based"
    criteria = criteria_of(result)
    assert criteria["rule_alternative"]["status"] == "fail"
    assert "civil_defense_approval" in criteria["rule_alternative"]["note"]
    assert criteria["target_defined"]["status"] == "fail"
    assert criteria["history_sufficient"]["status"] == "fail"
    assert "civil_defense_approval" in result["ruleAlternative"]
    assert result["evaluations"] == []


def test_demo_c_without_the_approval_column_needs_more_data(monkeypatch):
    frame = pd.read_csv(demo_data.DEMO_C_FILE).drop(columns=["civil_defense_approval"])
    use_frame(monkeypatch, frame, "stand_in")
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    check_every_criterion_has_a_note(result)
    assert result["decision"] == "needs_more_data"
    assert criteria_of(result)["target_defined"]["status"] == "fail"
    assert any("Agree the target" in item for item in result["nextSteps"])


def test_missing_target_returns_needs_more_data():
    project_id = approved_project("A", "proj_no_target", {"targetVariable": "Patient satisfaction score"})
    stubs.update_project(project_id, {"demo": "A"})
    result = feasibility.assess(project_id)
    check_every_criterion_has_a_note(result)
    assert result["decision"] == "needs_more_data"
    assert criteria_of(result)["target_defined"]["status"] == "fail"
    assert result["evaluations"] == []


def test_no_dataset_needs_more_data():
    project_id = approved_project("A", "proj_without_data")
    stubs.update_project(project_id, {"demo": None})
    result = feasibility.assess(project_id)
    check_every_criterion_has_a_note(result)
    assert result["decision"] == "needs_more_data"
    assert criteria_of(result)["data_available"]["status"] == "fail"
    assert result["origin"] == "computed"


def test_less_than_one_season_needs_more_data(monkeypatch):
    frame = pd.read_csv(demo_data.DEMO_A_FILE)
    frame = frame[frame["visit_date"] >= "2023-11-01"].reset_index(drop=True)
    use_frame(monkeypatch, frame, "stand_in")
    project_id = approved_project("A")
    result = feasibility.assess(project_id)
    assert result["decision"] == "needs_more_data"
    assert criteria_of(result)["history_sufficient"]["status"] == "fail"


def test_models_that_do_not_beat_naive_lead_to_no_go(monkeypatch):
    project_id = approved_project("A")
    real = feasibility.runner.run_forecasting

    def weaker(df, spec, models=None, progress=None):
        report = real(df, spec, ["naive_seasonal", "linear_regression"], progress)
        report.best.value = report.naive.value * 0.97
        return report

    monkeypatch.setattr(feasibility.runner, "run_forecasting", weaker)
    result = feasibility.assess(project_id, refresh=True)
    assert result["decision"] == "no_go"
    assert "keep the simple rule" in result["recommendedBaseline"]


def test_feasibility_needs_an_approved_problem():
    with pytest.raises(AppError) as error:
        feasibility.assess("proj_unknown")
    assert error.value.code == "VALIDATION"
    assert error.value.details == {"needsApproval": True}


def test_result_is_cached_until_refresh(monkeypatch):
    project_id = approved_project("C")
    first = feasibility.assess(project_id)
    calls = []
    monkeypatch.setattr(feasibility.data_profile, "profile", lambda *args: calls.append(1))
    assert feasibility.assess(project_id) == first
    assert calls == []


def test_new_problem_version_invalidates_the_cache():
    project_id = approved_project("C")
    feasibility.assess(project_id)
    cached = repository.get_feasibility(project_id, "en")
    approved_project("C", problem_changes={"version": 2})
    feasibility.assess(project_id)
    assert repository.get_feasibility(project_id, "en")["cache_key"] != cached["cache_key"]


def test_arabic_notes_follow_the_interview_language():
    project_id = approved_project("C")
    result = feasibility.assess(project_id, locale="ar")
    criteria = criteria_of(result)
    assert "قاعدة" in criteria["rule_alternative"]["note"]
    assert "عدد الصفوف" in criteria["data_available"]["note"]


def test_live_mode_uses_the_recorded_claude_judgment(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "live")
    project_id = approved_project("C")
    stubs.REPLAY["feasibility"] = 1
    result = feasibility.assess(project_id)
    criteria = criteria_of(result)
    assert criteria["business_fit"]["note"].startswith("The permits office manager")
    assert result["decision"] == "no_go"
    assert result["origin"] == "simulated"
    assert "Add the civil-defense check to the submission form." in result["nextSteps"]


def test_claude_sees_summaries_but_never_rows(monkeypatch):
    prompts = []

    def capture(schema, prompt, images=None, *, route, effort, module):
        prompts.append(prompt)
        return stubs.complete_structured(schema, prompt, route=route, effort=effort, module=module)

    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", capture)
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    assert len(prompts) == 1
    assert "civil_defense_approval" in prompts[0]
    assert "P-24-0001" not in prompts[0]
    assert "DATA SUMMARY (no rows are shared)" in prompts[0]
    assert result["origin"] == "simulated"


def test_live_claude_on_real_data_is_labelled_ai(monkeypatch):
    def gateway(schema, prompt, images=None, *, route, effort, module):
        return stubs.complete_structured(schema, prompt, route=route, effort=effort, module=module)

    frame = pd.read_csv(demo_data.DEMO_C_FILE)
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", gateway)
    use_frame(monkeypatch, frame, "data_module")
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    assert result["origin"] == "ai"
    assert not any("stand-in" in item for item in result["limitations"])


def test_claude_failure_falls_back_to_fixed_rules(monkeypatch):
    def broken(schema, prompt, images=None, *, route, effort, module):
        raise RuntimeError("overloaded")

    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", broken)
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    criteria = criteria_of(result)
    assert criteria["business_fit"]["status"] == "warn"
    assert "Claude could not be reached" in criteria["business_fit"]["note"]
    assert result["decision"] == "no_go"


def test_events_report_progress():
    project_id = approved_project("C")
    feasibility.assess(project_id)
    actions = [event["action"] for event in stubs.EVENTS]
    assert actions[0] == "Checking data readiness"
    assert actions[-1] == "Feasibility decision: no_go"


def test_target_matching_understands_arabic_words():
    frame = pd.read_csv(demo_data.DEMO_A_FILE).head(50)
    column = data_profile.find_target_column(frame, "عدد زيارات الطوارئ لكل مستشفى لكل مناوبة", "visit_date")
    assert column == "er_visits"


def test_data_module_is_used_when_it_returns_a_file(monkeypatch, tmp_path):
    path = tmp_path / "clean.csv"
    pd.read_csv(demo_data.DEMO_C_FILE).head(120).to_csv(path, index=False)
    monkeypatch.setattr(data_bridge, "data_get_clean_dataset", lambda project_id: path)
    dataset = data_bridge.load_dataset("proj_x", "C")
    assert dataset.source == "data_module" and len(dataset.frame) == 120
    monkeypatch.setattr(data_bridge, "data_get_clean_dataset", lambda project_id: None)
    assert data_bridge.load_dataset("proj_x", "C").source == "stand_in"


def test_router_returns_the_assessment_in_the_envelope(client):
    project_id = approved_project("C")
    response = client.get("/api/projects/" + project_id + "/feasibility")
    body = response.json()
    assert response.status_code == 200 and body["ok"] is True
    assert body["data"]["decision"] == "no_go"
    assert body["origin"] == "simulated"
    scenario = client.get("/api/projects/" + project_id + "/feasibility?scenario=go").json()
    assert scenario["data"]["decision"] == "go"


def test_router_asks_for_approval_first(client):
    response = client.get("/api/projects/proj_missing/feasibility")
    body = response.json()
    assert response.status_code == 422
    assert body["error"]["code"] == "VALIDATION"
    assert body["error"]["details"]["needsApproval"] is True
