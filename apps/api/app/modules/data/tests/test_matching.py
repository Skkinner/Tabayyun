"""Matching service (WBS 3.5.1): labeled pairs, confidence bands, approvals, decisions, merged preview."""
from __future__ import annotations

import pandas as pd
import pytest

from app.modules.data import stubs
from app.modules.data.rules import hospitals
from app.modules.data.services import matching, profiling

ROOT = profiling.DATASET_FILES["ds_er_visits"].parent


@pytest.fixture()
def session():
    matching.reset()
    return matching.session_for("p1", "ds_er_visits", "ds_hospitals")


@pytest.fixture(scope="module")
def truth() -> dict[str, str]:
    """Raw hospital spelling → hospital_id from the answer key (row by row)."""
    raw = profiling.read_table(profiling.DATASET_FILES["ds_er_visits"]).reset_index(drop=True)
    clean = pd.read_csv(ROOT / "er_visits_clean.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    pairs = {}
    for a, b in zip(raw["hospital"], clean["hospital_id"]):
        if a and b:
            assert pairs.setdefault(a, b) == b   # every spelling means one hospital
    return pairs


# ------------------------------------------------------------------ bands

@pytest.mark.parametrize("confidence,expected", [(1.0, "auto"), (0.9, "auto"), (0.89, "needs_review"),
                                                 (0.7, "needs_review"), (0.69, "unmatched"), (0.0, "unmatched")])
def test_confidence_bands(confidence, expected):
    assert matching.band(confidence) == expected


# ------------------------------------------------------------------ labeled pairs (Demo A)

def test_every_demo_a_spelling_links_to_the_right_hospital(session, truth):
    assert {m.left_value for m in session.matches} == set(truth)
    for m in session.matches:
        assert m.right_key == truth[m.left_value], m


def test_codes_are_reviewed_names_are_automatic(session):
    by_value = {m.left_value: m for m in session.matches}
    assert by_value["KAH - Makkah"].status == "needs_review" and by_value["KAH - Makkah"].method == "code"
    assert by_value["مستشفى الملك عبدالعزيز"].status == "auto"
    assert not any(m.status == "unmatched" for m in session.matches)


def test_review_matches_open_approval_requests(session):
    review = [m for m in session.matches if m.status == "needs_review"]
    assert review and set(session.requests) == {m.id for m in review}
    for m in review:
        assert stubs._APPROVALS[session.requests[m.id]].options == ["accepted", "rejected"]


def test_engine_is_the_reference_list_for_a_small_directory(session):
    assert session.engine == "reference"


# ------------------------------------------------------------------ decisions and preview

def test_accept_and_reject_change_the_counts(session):
    before = matching.to_result(session)
    review = [m for m in session.matches if m.status == "needs_review"]
    matching.decide(session, [(review[0].id, "accepted"), (review[1].id, "rejected")])
    after = matching.to_result(session)
    assert after.matched_count == before.matched_count + 1
    assert after.unmatched_count == before.unmatched_count + 1
    assert stubs._APPROVALS[session.requests[review[0].id]].decision == "accepted"


def test_bad_decisions_change_nothing(session):
    auto = next(m for m in session.matches if m.status == "auto")
    review = next(m for m in session.matches if m.status == "needs_review")
    for bad in ([("m_999", "accepted")], [(review.id, "maybe")], [(auto.id, "rejected")]):
        with pytest.raises(ValueError):
            matching.decide(session, [(review.id, "accepted"), *bad])
    assert review.status == "needs_review"


def test_merged_preview_adds_the_directory_and_hides_personal_data(session):
    result = matching.to_result(session)
    assert 0 < len(result.merged_preview) <= matching.PREVIEW_ROWS
    row = result.merged_preview[0]
    assert row["hospital_id"].startswith("H-") and row["ref_name_en"] and row["ref_beds"]
    assert row["supervisor_name"] == "[MASKED]" and row["supervisor_mobile"] == "[MASKED]"


def test_rejected_values_are_not_merged(session):
    review = next(m for m in session.matches if m.status == "needs_review")
    matching.decide(session, [(review.id, "rejected")])
    merged = matching.merged_frame(session)
    assert merged.loc[merged["hospital"] == review.left_value, "hospital_id"].isna().all()


def test_skip_returns_an_empty_result(session):
    r = matching.to_result(session, skipped=True)
    assert r.skipped and r.matches == [] and r.merged_preview == []


def test_inputs_are_not_modified():
    left = pd.DataFrame({"h": ["King Fahd Hospital", "KAH - Makkah", ""]})
    right = hospitals.load_directory()
    before_l, before_r = left.copy(), right.copy()
    matching.integrate_frames("p2", left, right, "h", "hospital_id", "name_en")
    pd.testing.assert_frame_equal(left, before_l)
    pd.testing.assert_frame_equal(right, before_r)


# ------------------------------------------------------------------ large tables

def test_large_table_uses_blocked_linkage_without_splink(monkeypatch):
    monkeypatch.setattr(matching, "_splink_available", lambda: False)
    monkeypatch.setattr(matching, "SPLINK_MIN_ROWS", 3)
    right = pd.DataFrame({"id": ["a", "b", "c", "d"],
                          "name": ["King Fahd Hospital", "King Faisal Hospital", "Ohud Hospital", "Miqat Hospital"]})
    left = pd.DataFrame({"n": ["king fahd hospital", "Ohud Hospitl", "Zzz"]})
    s = matching.integrate_frames("p3", left, right, "n", "id", "name")
    by = {m.left_value: m for m in s.matches}
    assert s.engine == "blocked-fuzzy"
    assert by["king fahd hospital"].right_key == "a" and by["king fahd hospital"].status == "auto"
    assert by["Ohud Hospitl"].right_key == "c"
    assert by["Zzz"].status == "unmatched" and by["Zzz"].right_key is None


# ------------------------------------------------------------------ router

@pytest.fixture()
def client():
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from app.modules.data.router import router

    matching.reset()
    app = fastapi.FastAPI()
    app.include_router(router, prefix="/api")
    return TestClient(app)


BODY = {"leftDatasetId": "ds_er_visits", "rightDatasetId": "ds_hospitals"}


def test_router_integration_is_computed(client):
    body = client.post("/api/projects/p1/integration", json=BODY).json()
    assert body["ok"] and body["origin"] == "computed"
    assert body["data"]["joinKeys"] == [{"left": "hospital", "right": "name_en"}]
    assert body["data"]["matchedCount"] > 0


def test_router_decisions(client):
    matches = client.post("/api/projects/p1/integration", json=BODY).json()["data"]["matches"]
    review = next(m for m in matches if m["status"] == "needs_review")
    r = client.post("/api/projects/p1/integration/decisions",
                    json={**BODY, "decisions": [{"matchId": review["id"], "decision": "accepted"}]})
    assert r.status_code == 200
    assert next(m for m in r.json()["data"]["matches"] if m["id"] == review["id"])["status"] == "accepted"
    bad = client.post("/api/projects/p1/integration/decisions",
                      json={**BODY, "decisions": [{"matchId": "m_999", "decision": "accepted"}]})
    assert bad.status_code == 422


def test_router_other_pairs_are_not_found_but_can_be_skipped(client):
    r = client.post("/api/projects/p1/integration", json={"leftDatasetId": "a", "rightDatasetId": "b"})
    assert r.status_code == 404 and r.json()["error"]["code"] == "NOT_FOUND"
    r = client.post("/api/projects/p1/integration", json={"leftDatasetId": "a", "rightDatasetId": "b", "skip": True})
    assert r.status_code == 200 and r.json()["data"]["skipped"] is True


# ------------------------------------------------------------------ column mapping (3.5.2)
def test_column_mapping_changes_the_join_key_and_reruns_matching(session):
    assert (session.left_column, session.right_name) == ("hospital", "name_en")
    by_region = matching.session_for("p1", "ds_er_visits", "ds_hospitals", "region", "name_en")
    result = matching.to_result(by_region)
    assert result.join_keys[0].left == "region"
    assert result.matched_count == 0   # region names are not hospital names: nothing links
    back = matching.session_for("p1", "ds_er_visits", "ds_hospitals", "hospital", "name_ar")
    again = matching.to_result(back)
    assert again.join_keys[0].right == "name_ar" and again.matched_count == 70
    shown = [m.right_value for m in again.matches if m.right_value]
    assert shown and not any(v.isascii() for v in shown)   # the Arabic names are shown


def test_same_mapping_keeps_the_decisions(session):
    review = next(m for m in session.matches if m.status == "needs_review")
    matching.decide(session, [(review.id, "accepted")])
    same = matching.session_for("p1", "ds_er_visits", "ds_hospitals", "hospital", "name_en")
    assert same is session and next(m for m in same.matches if m.id == review.id).status == "accepted"


@pytest.mark.parametrize(
    ("left", "right"), [("nope", "name_en"), ("hospital", "nope"), ("supervisor_mobile", "name_en")]
)
def test_bad_or_personal_columns_are_refused(session, left, right):
    with pytest.raises(ValueError):
        matching.session_for("p1", "ds_er_visits", "ds_hospitals", left, right)
    assert matching.session_for("p1", "ds_er_visits", "ds_hospitals") is session   # nothing changed


def test_router_column_mapping(client):
    mapped = {**BODY, "leftColumn": "region", "rightColumn": "name_ar"}
    r = client.post("/api/projects/p1/integration", json=mapped)
    assert r.status_code == 200 and r.json()["data"]["joinKeys"] == [{"left": "region", "right": "name_ar"}]
    bad = client.post("/api/projects/p1/integration", json={**BODY, "leftColumn": "supervisor_mobile"})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "VALIDATION"


# ------------------------------------------------------------------ skip and the way back (3.5.2)
def test_skip_is_kept_and_can_be_undone(session):
    review = next(m for m in session.matches if m.status == "needs_review")
    matching.decide(session, [(review.id, "accepted")])
    matching.set_skipped(session, True)
    assert matching.to_result(session).skipped and matching.to_result(session).matches == []
    assert matching.session_for("p1", "ds_er_visits", "ds_hospitals").skipped   # a reload keeps it
    matching.set_skipped(session, False)
    back = matching.to_result(session)
    assert not back.skipped and next(m for m in back.matches if m.id == review.id).status == "accepted"


def test_router_undo_skip(client):
    skip = client.post("/api/projects/p1/integration", json={**BODY, "skip": True}).json()["data"]
    assert skip["skipped"] is True
    assert client.post("/api/projects/p1/integration", json=BODY).json()["data"]["skipped"] is True
    back = client.post("/api/projects/p1/integration", json={**BODY, "resume": True}).json()["data"]
    assert back["skipped"] is False and back["matches"]
    client.post("/api/projects/p1/integration", json={**BODY, "skip": True})
    mapped = client.post("/api/projects/p1/integration", json={**BODY, "leftColumn": "hospital"}).json()["data"]
    assert mapped["skipped"] is False   # picking columns is also a way back
