"""Cleaning engine (WBS 3.4.1): plan, decisions, apply, script reproduction, export."""
from __future__ import annotations

import copy
import io
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

from app.modules.data import stubs
from app.modules.data.services import cleaning, profiling

API = Path(__file__).resolve().parents[4]          # apps/api
RAW = profiling.DATASET_FILES["ds_er_visits"]
MODEL_READY = RAW.parent / "er_visits_model_ready.csv"


@pytest.fixture(scope="module")
def planned():
    df = profiling.read_table(RAW)
    return df, cleaning.plan_frame(df, "ds_er_visits", source_name=RAW.name)


def fresh(planned, decision: str | None = "approved", **overrides: str) -> cleaning.Session:
    """A copy of the plan with every operation set to `decision`, except the rules in overrides."""
    session = copy.deepcopy(planned[1])
    for step in session.steps:
        step.decision = overrides.get(f"{step.rule}_{step.kind}", decision or "pending")
    return session


def read(content: bytes) -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(content), dtype=str, keep_default_na=False, encoding="utf-8-sig")


# ------------------------------------------------------------------ plan

def test_plan_has_deterministic_and_ambiguous_operations(planned):
    steps = planned[1].steps
    kinds = {(s.rule, s.kind) for s in steps}
    assert ("drop_aggregate_row", "deterministic") in kinds
    assert ("drop_duplicate", "deterministic") in kinds
    assert ("text_to_null", "ambiguous") in kinds      # 0 in staff_on_shift: zero or missing?
    assert ("map_hospital", "ambiguous") in kinds      # hospital codes score ≤ 85
    assert all(s.decision == "pending" for s in steps)
    assert [s.id for s in steps] == [f"op_{i:02d}" for i in range(1, len(steps) + 1)]


def test_counts_match_the_answer_key(planned):
    by = {(s.rule, s.kind): s.affected for s in planned[1].steps}
    assert by[("drop_aggregate_row", "deterministic")] == 10
    assert by[("drop_duplicate", "deterministic")] == 42
    assert by[("convert_hijri", "deterministic")] == 1111
    assert by[("map_region", "deterministic")] == 1239


def test_ambiguous_operations_ask_a_question_and_open_an_approval(planned):
    for s in planned[1].steps:
        if s.kind == "ambiguous":
            assert s.question and s.request_id and s.edits
        else:
            assert s.question is None and s.request_id is None


def test_operations_point_to_profiler_issues(planned):
    report = profiling.profile_frame(planned[0], "ds_er_visits")
    ids = {i.id for i in report.issues}
    assert {s.issue_id for s in planned[1].steps} <= ids


# ------------------------------------------------------------------ apply

def test_original_is_never_modified(planned):
    df, _ = planned
    before = df.copy()
    file_before = RAW.read_bytes()
    cleaning.export_csv(fresh(planned))
    pd.testing.assert_frame_equal(df, before)
    assert planned[1].raw.equals(before)
    assert RAW.read_bytes() == file_before


def test_nothing_approved_gives_the_original(planned):
    out = read(cleaning.export_csv(fresh(planned, "pending")))
    raw = profiling.read_table(RAW).reset_index(drop=True)
    pd.testing.assert_frame_equal(out, raw)


def test_all_approved_matches_the_model_ready_file(planned):
    out = read(cleaning.export_csv(fresh(planned))).rename(columns={"hospital": "hospital_id"})
    expected = pd.read_csv(MODEL_READY, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    assert len(out) == len(expected) == 3360
    shared = [c for c in out.columns if c in expected.columns]
    assert len(shared) == 9
    pd.testing.assert_frame_equal(out[shared], expected[shared])


def test_rejected_operation_is_not_applied_and_not_in_script(planned):
    session = fresh(planned, mask_pii_deterministic="rejected")
    out = read(cleaning.export_csv(session))
    assert "[MASKED]" not in set(out["supervisor_name"])
    script = cleaning.generate_script(session)
    assert "run('mask_pii'" not in script
    assert "[skipped: rejected]" in script


def test_rejected_ambiguous_zero_keeps_the_zeros(planned):
    yes = read(cleaning.export_csv(fresh(planned)))
    no = read(cleaning.export_csv(fresh(planned, text_to_null_ambiguous="rejected")))
    assert (no["staff_on_shift"] == "0").sum() > (yes["staff_on_shift"] == "0").sum()


# ------------------------------------------------------------------ script

def _run_script(session: cleaning.Session, tmp_path: Path) -> bytes:
    script = tmp_path / "cleaning_script.py"
    out = tmp_path / "cleaned.csv"
    script.write_text(cleaning.generate_script(session), encoding="utf-8")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(API), *sys.path]))
    subprocess.run([sys.executable, str(script), str(RAW), str(out)], cwd=API, env=env, check=True,
                   capture_output=True, timeout=300)
    return out.read_bytes()


@pytest.mark.parametrize("overrides", [
    {},                                                                    # everything approved
    {"map_hospital_ambiguous": "rejected", "text_to_null_ambiguous": "rejected"},
    {"drop_duplicate_deterministic": "pending", "normalize_digits_deterministic": "rejected"},
])
def test_generated_script_reproduces_the_cleaned_file_exactly(planned, tmp_path, overrides):
    session = fresh(planned, **overrides)
    assert _run_script(session, tmp_path) == cleaning.export_csv(session)


def test_script_is_valid_python(planned):
    compile(cleaning.generate_script(fresh(planned)), "cleaning_script.py", "exec")


# ------------------------------------------------------------------ decisions

def test_decide_records_history_and_answers_the_approval(planned):
    session = fresh(planned, None)
    amb = next(s for s in session.steps if s.kind == "ambiguous")
    cleaning.decide(session, [(amb.id, "approved"), ("op_01", "rejected")])
    assert amb.decision == "approved"
    assert [(h.operation_id, h.decision) for h in session.history] == [(amb.id, "approved"), ("op_01", "rejected")]
    assert stubs._APPROVALS[amb.request_id].decision == "approved"


def test_unknown_operation_changes_nothing(planned):
    session = fresh(planned, None)
    with pytest.raises(ValueError):
        cleaning.decide(session, [("op_01", "approved"), ("op_99", "approved")])
    assert session.steps[0].decision == "pending" and not session.history


def test_quality_goes_up_after_cleaning(planned):
    session = fresh(planned)
    result = cleaning.to_result(session)
    assert result.quality_before == pytest.approx(91.0)
    assert result.quality_after > result.quality_before


def test_preview_is_capped_but_counts_are_full(planned):
    result = cleaning.to_result(fresh(planned, None))
    for op in result.operations:
        shown = sum(c.operation_id == op.id for c in result.changes)
        assert shown == min(op.affected_cells, cleaning.MAX_PREVIEW)


# ------------------------------------------------------------------ router

@pytest.fixture(scope="module")
def client(planned):
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from app.modules.data.router import router

    cleaning._SESSIONS[(cleaning.DEFAULT_PROJECT, "ds_er_visits")] = copy.deepcopy(planned[1])
    app = fastapi.FastAPI()
    app.include_router(router, prefix="/api")
    yield TestClient(app)
    cleaning.reset("ds_er_visits")


def test_router_cleaning_is_computed_for_demo_a(client):
    body = client.get("/api/datasets/ds_er_visits/cleaning").json()
    assert body["ok"] and body["origin"] == "computed"
    assert body["data"]["operations"][0]["rule"] == "drop_aggregate_row"
    assert "script" in body["data"] and "qualityAfter" in body["data"]


def test_router_decisions_and_export(client):
    ops = client.get("/api/datasets/ds_er_visits/cleaning").json()["data"]["operations"]
    r = client.post("/api/datasets/ds_er_visits/cleaning/decisions",
                    json=[{"operationId": o["id"], "decision": "approved"} for o in ops])
    assert r.status_code == 200
    assert all(o["decision"] == "approved" for o in r.json()["data"]["operations"])
    csv = client.get("/api/datasets/ds_er_visits/cleaning/export")
    assert csv.content.startswith("﻿".encode("utf-8"))
    assert len(read(csv.content)) == 3360


def test_router_unknown_operation_is_422(client):
    r = client.post("/api/datasets/ds_er_visits/cleaning/decisions",
                    json=[{"operationId": "op_99", "decision": "approved"}])
    assert r.status_code == 422 and r.json()["error"]["code"] == "VALIDATION"


def test_router_other_datasets_still_use_the_fixture(client):
    body = client.get("/api/datasets/ds_hajj_stats/cleaning").json()
    assert body["origin"] == "simulated"


def test_undo_puts_the_operation_back_to_pending(planned):
    session = fresh(planned, None)
    op = session.steps[0]
    cleaning.decide(session, [(op.id, "approved")])
    cleaning.decide(session, [(op.id, "pending")])
    assert op.decision == "pending"
    assert [h.decision for h in session.history] == ["approved", "undone"]
    assert cleaning.export_csv(session) == cleaning.export_csv(fresh(planned, None))


def test_personal_data_is_never_in_the_result(planned):
    result = cleaning.to_result(fresh(planned))
    masked = [c for c in result.changes if c.operation_id in {s.id for s in planned[1].steps if s.rule == "mask_pii"}]
    assert masked and all(c.before == cleaning.HIDDEN for c in masked)
