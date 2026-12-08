import json
import os
import random
from pathlib import Path

import pandas as pd
import pytest

from app.modules.discovery import core_bridge, data_bridge, demo_data, repository, stubs
from app.modules.discovery.core_bridge import AppError
from app.modules.discovery.ml import features
from app.modules.discovery.schemas import FeasibilityResult
from app.modules.discovery.services import data_profile, feasibility
from app.modules.discovery.tests.fakes import recorded_gateway, store_core_project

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
    assert (
        criteria["target_defined"]["status"] == "pass" and "er_visits" in criteria["target_defined"]["note"]
    )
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
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway())
    project_id = approved_project("C")
    stubs.REPLAY["feasibility"] = 1
    result = feasibility.assess(project_id)
    criteria = criteria_of(result)
    assert criteria["business_fit"]["note"].startswith("The permits office manager")
    assert result["decision"] == "no_go"
    assert result["origin"] == "simulated"
    assert "Add the civil-defense check to the submission form." in result["nextSteps"]


def test_claude_sees_summaries_but_never_rows(monkeypatch):
    calls = []
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway(calls))
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    assert len(calls) == 1
    assert calls[0]["route"] == "feasibility"
    assert "civil_defense_approval" in calls[0]["user"]
    assert "P-24-0001" not in calls[0]["text"]
    assert "DATA SUMMARY (no rows are shared)" in calls[0]["user"]
    assert result["origin"] == "simulated"


def test_live_claude_on_real_data_is_labelled_ai(monkeypatch):
    frame = pd.read_csv(demo_data.DEMO_C_FILE)
    monkeypatch.setenv("LLM_MODE", "live")
    monkeypatch.setattr(core_bridge, "core_complete_structured", recorded_gateway())
    use_frame(monkeypatch, frame, "data_module")
    project_id = approved_project("C")
    result = feasibility.assess(project_id)
    assert result["origin"] == "ai"
    assert not any("stand-in" in item for item in result["limitations"])


def test_claude_failure_falls_back_to_fixed_rules(monkeypatch):
    def broken(schema, prompt, images=(), **rest):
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


def test_the_data_module_demo_a_file_is_only_used_for_demo_a(monkeypatch, tmp_path):
    folder = tmp_path / "demo_a"
    folder.mkdir()
    path = folder / "er_visits_model_ready.csv"
    pd.read_csv(demo_data.DEMO_A_FILE).head(200).to_csv(path, index=False)
    monkeypatch.setattr(data_bridge, "data_get_clean_dataset", lambda project_id: path)
    assert data_bridge.load_dataset("proj_x", "A").source == "data_module"
    assert data_bridge.load_dataset("proj_x", "C").source == "stand_in"
    assert data_bridge.load_dataset("proj_x", None) is None
    monkeypatch.setattr(data_bridge, "data_get_summary", lambda project_id: {"qualityScore": 91})
    assert data_bridge.get_data_summary("proj_x", "A") == {"qualityScore": 91}
    assert data_bridge.get_data_summary("proj_x", "C") is None


def test_several_rows_on_the_same_day_are_added_up():
    frame = pd.DataFrame({"day": ["2024-01-01", "2024-01-01", "2024-01-02"], "visits": [10, 5, 7]})
    built = features.build_features(frame, "day", "visits")
    assert list(built["target"]) == [15, 7]


def demo_a_by_shift(hospitals):
    daily = pd.read_csv(demo_data.DEMO_A_FILE)
    daily = daily[daily["hospital_id"].isin(hospitals)]
    rows = []
    for _, row in daily.iterrows():
        for shift, share in [("morning", 0.4), ("evening", 0.35), ("night", 0.25)]:
            rows.append(
                {
                    "visit_date": row["visit_date"],
                    "region": row["region"],
                    "hospital_id": row["hospital_id"],
                    "shift": shift,
                    "er_visits": int(round(row["er_visits"] * share)),
                }
            )
    return pd.DataFrame(rows)


def holdout_rows(result):
    for item in result["limitations"]:
        if item.startswith("Holdout:"):
            return int(item.split("(")[1].split(" ")[0].replace(",", ""))
    return None


def test_rows_per_shift_are_forecast_per_hospital_and_shift(monkeypatch):
    project_id = approved_project("A")
    use_frame(monkeypatch, demo_a_by_shift(["H01", "H02"]), "data_module")
    per_shift = feasibility.assess(project_id, refresh=True)
    daily = pd.read_csv(demo_data.DEMO_A_FILE)
    two_hospitals = daily[daily["hospital_id"].isin(["H01", "H02"])].reset_index(drop=True)
    use_frame(monkeypatch, two_hospitals, "data_module")
    per_day = feasibility.assess(project_id, refresh=True)
    assert per_shift["decision"] == "go"
    assert holdout_rows(per_shift) == 3 * holdout_rows(per_day)
    assert not any("not per shift" in item for item in per_shift["limitations"])
    assert any("not per shift" in item for item in per_day["limitations"])


HAJJ_STARTS = {
    1441: "2020-07-22",
    1442: "2021-07-11",
    1443: "2022-06-30",
    1444: "2023-06-19",
    1445: "2024-06-07",
}
HAJJ_DAY_FACTOR = {7: 1.3, 8: 1.8, 9: 2.6, 10: 2.9, 11: 2.4, 12: 2.0, 13: 1.6, 14: 1.2}


def hajj_windows():
    rng = random.Random(1446)
    rows = []
    for year, start in HAJJ_STARTS.items():
        level = 40 + 260 * features.HAJJ_PILGRIMS[year] / 1000000
        for day in range(1, 15):
            visit_date = (pd.Timestamp(start) + pd.Timedelta(days=day - 1)).date().isoformat()
            for hospital, size in [("H1", 1.0), ("H2", 0.6), ("H3", 1.4)]:
                for shift, factor in [("morning", 1.15), ("evening", 1.0), ("night", 0.75)]:
                    mean = level * size * factor * HAJJ_DAY_FACTOR.get(day, 1.0)
                    visits = max(3, int(rng.gauss(mean, mean * 0.12)))
                    rows.append(
                        {
                            "visit_date": visit_date,
                            "hospital_id": hospital,
                            "shift": shift,
                            "er_visits": visits,
                        }
                    )
    return pd.DataFrame(rows)


def test_only_windows_around_hajj_switch_to_season_features():
    windows = hajj_windows()
    windows["date"] = pd.to_datetime(windows["visit_date"])
    assert features.is_season_data(windows)
    daily = pd.read_csv(demo_data.DEMO_A_FILE)
    daily["date"] = pd.to_datetime(daily["visit_date"])
    assert not features.is_season_data(daily)
    built = features.build_features(hajj_windows(), "visit_date", "er_visits", "hospital_id")
    assert features.is_season_frame(built)
    assert features.numeric_features(built) == features.SEASON_FEATURES
    assert "season_day" in features.category_features(built)


def test_hajj_windows_are_measured_against_last_year_with_the_season_note(monkeypatch):
    project_id = approved_project("A")
    use_frame(monkeypatch, hajj_windows(), "data_module")
    result = feasibility.assess(project_id, refresh=True)
    assert any("short window around Hajj" in item for item in result["limitations"])
    maes = {item["model"]: item["value"] for item in result["evaluations"] if item["metric"] == "MAE"}
    assert maes["naive_seasonal"] is not None and maes["linear_regression"] is not None
    assert result["decision"] == "go"


def test_demo_c_is_still_no_go_after_a_restart():
    project_id = approved_project("C")
    store_core_project(project_id, "C")
    stubs.PROJECTS.clear()
    result = feasibility.assess(project_id, refresh=True)
    assert result["decision"] == "no_go"


def test_demo_a_data_is_found_after_a_restart():
    project_id = approved_project("A")
    store_core_project(project_id, "A")
    stubs.PROJECTS.clear()
    project = core_bridge.get_project(project_id)
    dataset = data_bridge.load_dataset(project_id, project["demo"])
    assert dataset is not None and dataset.source == "stand_in"


def test_rewriting_the_same_data_keeps_the_cached_result(monkeypatch, tmp_path):
    project_id = approved_project("A")
    path = tmp_path / "clean.csv"
    frame = pd.read_csv(demo_data.DEMO_A_FILE)
    frame = frame[frame["hospital_id"].isin(["H01", "H02"])].reset_index(drop=True)
    stamp = [1_700_000_000]

    def rewrite(_project_id):
        frame.to_csv(path, index=False)
        stamp[0] += 60
        os.utime(path, (stamp[0], stamp[0]))
        return path

    trained = []
    train = feasibility.train_models

    def counted(*args):
        trained.append(1)
        return train(*args)

    monkeypatch.setattr(data_bridge, "data_get_clean_dataset", rewrite)
    monkeypatch.setattr(feasibility, "train_models", counted)
    first = feasibility.assess(project_id, locale="en")
    assert feasibility.assess(project_id, locale="en") == first
    feasibility.assess(project_id, locale="ar")
    assert len(trained) == 1
    frame.loc[0, "er_visits"] += 1
    feasibility.assess(project_id, locale="en")
    assert len(trained) == 2
