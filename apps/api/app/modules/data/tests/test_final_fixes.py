"""Fahad's review of Mon 7 Dec (regression tests): demo files per project, stale approvals, project
stages, decisions that survive a restart."""
import pytest

from app.modules.data import stubs
from app.modules.data.services import cleaning, matching, project_link

DS, REF = "ds_er_visits", "ds_hospitals"


@pytest.fixture(autouse=True)
def _fresh():
    cleaning.reset()
    matching.reset()
    stubs._APPROVALS.clear()
    yield
    cleaning.reset()
    matching.reset()


def _open_matching(project_id: str) -> list:
    return [r for r in stubs._APPROVALS.values() if r.project_id == project_id and r.decision is None
            and r.context.get("on_decide") == "data.matching"]


# ------------------------------------------------------------------ 3. stale approvals
def test_running_matching_again_closes_the_old_questions():
    first = matching.session_for("prj_q", DS, REF)
    review = sum(m.status == "needs_review" for m in first.matches)
    matching.session_for("prj_q", DS, REF, "hospital", "name_ar")   # runs again (column mapping)
    matching.session_for("prj_q", DS, REF, "hospital", "name_en")   # and again
    assert len(_open_matching("prj_q")) == review   # 16, not 48


def test_planning_cleaning_again_closes_the_old_questions():
    session = cleaning.session_for(DS, "prj_q")
    ambiguous = sum(s.kind == "ambiguous" for s in session.steps)
    cleaning._SESSIONS.clear()   # an API restart
    cleaning.session_for(DS, "prj_q")
    open_ = [r for r in stubs._APPROVALS.values() if r.project_id == "prj_q" and r.decision is None
             and r.context.get("on_decide") == "data.cleaning"]
    assert len(open_) == ambiguous


# ------------------------------------------------------------------ 5. decisions survive a restart
@pytest.fixture()
def saved_state(monkeypatch, tmp_path):
    monkeypatch.setenv("TALIA_DATA_STATE", "on")
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    try:
        from app.core.config import get_settings

        get_settings.cache_clear()
        yield
        get_settings.cache_clear()
    except ImportError:
        yield


def test_cleaning_decisions_survive_a_restart(saved_state):
    session = cleaning.session_for(DS, "prj_r")
    ops = [s.id for s in session.steps]
    cleaning.decide(session, [(ops[0], "approved"), (ops[1], "rejected")])
    history = len(session.history)
    cleaning._SESSIONS.clear()   # the API restarts: memory is gone
    again = cleaning.session_for(DS, "prj_r")
    decisions = {s.id: s.decision for s in again.steps}
    assert decisions[ops[0]] == "approved" and decisions[ops[1]] == "rejected"
    assert all(d == "pending" for op, d in decisions.items() if op not in ops[:2])
    assert len(again.history) == history


def test_match_decisions_and_skip_survive_a_restart(saved_state):
    link = matching.session_for("prj_r", DS, REF)
    review = next(m for m in link.matches if m.status == "needs_review")
    matching.decide(link, [(review.id, "accepted")])
    matching._SESSIONS.clear()
    cleaning._SESSIONS.clear()
    again = matching.session_for("prj_r", DS, REF)
    assert next(m for m in again.matches if m.left_value == review.left_value).status == "accepted"
    matching.set_skipped(again, True)
    matching._SESSIONS.clear()
    assert matching.session_for("prj_r", DS, REF).skipped


def test_saved_state_is_off_in_the_other_tests():
    session = cleaning.session_for(DS, "prj_off")
    cleaning.decide(session, [(session.steps[0].id, "approved")])
    cleaning._SESSIONS.clear()
    assert cleaning.session_for(DS, "prj_off").steps[0].decision == "pending"


# ------------------------------------------------------------------ 2 and 4. with a real database
def test_stages_are_marked_on_the_project(core_db):
    sqlmodel = pytest.importorskip("sqlmodel")
    from app.core.db import ProjectRow, get_engine

    project = core_db("prj_stages", demo="A")

    def stages():
        with sqlmodel.Session(get_engine()) as s:
            row = s.get(ProjectRow, project)
            return row.stages, row.current_stage

    assert project_link.mark_stage(project, "data", "done")
    assert stages() == ({**stages()[0], "data": "done"}, "quality")   # current stage moves on
    session = cleaning.session_for(DS, project)
    project_link.cleaning_stage(project, session)
    assert stages()[0]["cleaning"] == "needs_review"
    cleaning.decide(session, [(s.id, "approved") for s in session.steps])
    project_link.cleaning_stage(project, session)
    assert stages()[0]["cleaning"] == "done"
    link = matching.session_for(project, DS, REF)
    project_link.integration_stage(project, link)
    assert stages()[0]["integration"] in ("done", "needs_review")
    matching.set_skipped(link, True)
    project_link.integration_stage(project, link)
    assert stages()[0]["integration"] == "skipped"
    assert not project_link.mark_stage(project, "data", "in_progress")   # done is never moved back
    assert not project_link.mark_stage("prj_missing", "data", "done")    # unknown project: nothing


def test_demo_files_are_listed_for_demo_a_projects_only(core_db):
    fastapi = pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient

    from app.modules.data import router as data_router

    app = fastapi.FastAPI()
    app.include_router(data_router.router, prefix="/api")
    client = TestClient(app)
    a, c = core_db("prj_list_a", demo="A"), core_db("prj_list_c", demo="C")
    ids_a = [d["id"] for d in client.get(f"/api/projects/{a}/datasets").json()["data"]]
    ids_c = [d["id"] for d in client.get(f"/api/projects/{c}/datasets").json()["data"]]
    assert "ds_er_visits" in ids_a and "ds_er_visits" not in ids_c


def test_rerun_leaves_one_pending_request_per_question_in_core(core_db):
    pytest.importorskip("sqlmodel")
    from app.core import approvals as core_approvals

    project = core_db("prj_core_q", demo="A")
    first = matching.session_for(project, DS, REF)
    review = sum(m.status == "needs_review" for m in first.matches)
    matching.session_for(project, DS, REF, "hospital", "name_ar")
    pending = [r for r in core_approvals.list_requests(project_id=project, status="pending")
               if r.agent == "matching"]
    assert len(pending) == review
