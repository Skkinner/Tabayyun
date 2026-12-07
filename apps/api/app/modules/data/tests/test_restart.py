"""Fahad's review after merging PR #11: what happens after an API restart.

1. public.py sees the project's own cleaned data (and its link) without anyone opening a page.
2. A question answered in the approvals list while the session was not in memory keeps its answer,
   and does not come back as a new question. Same for matching.
"""
import pytest

from app.modules.data import public, stubs
from app.modules.data.services import approvals_bridge, cleaning, matching

DS, REF = "ds_er_visits", "ds_hospitals"


@pytest.fixture()
def saved_state(monkeypatch, tmp_path):
    monkeypatch.setenv("TALIA_DATA_STATE", "on")
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    try:
        from app.core.config import get_settings

        get_settings.cache_clear()
    except ImportError:
        get_settings = None
    cleaning.reset()
    matching.reset()
    stubs._APPROVALS.clear()
    yield
    cleaning.reset()
    matching.reset()
    if get_settings is not None:
        get_settings.cache_clear()


def _restart(keep_requests: bool = True):
    """Memory is gone. keep_requests: the approval requests live on (core keeps them)."""
    cleaning._SESSIONS.clear()
    matching._SESSIONS.clear()
    if not keep_requests:
        stubs._APPROVALS.clear()


def _open(project_id: str, handler: str) -> list:
    return [r for r in stubs._APPROVALS.values() if r.project_id == project_id and r.decision is None
            and r.context.get("on_decide") == handler]


# ------------------------------------------------------------------ 1. public.py after a restart
def test_public_sees_the_saved_cleaning_after_a_restart(saved_state):
    session = cleaning.session_for(DS, "prj_restart")
    drop = next(s for s in session.steps if s.rule == "drop_aggregate_row")
    cleaning.decide(session, [(drop.id, "approved")])
    rows = len(cleaning.cleaned_frame(session))
    _restart()
    path = public.get_clean_dataset("prj_restart")
    assert path is not None and path.name != "er_visits_model_ready.csv"
    with path.open(encoding="utf-8") as f:
        assert sum(1 for _ in f) - 1 == rows < len(session.raw)
    summary = public.get_summary("prj_restart")
    assert summary is not None and summary.origin == "computed" and summary.rows == rows


def test_public_sees_the_saved_link_after_a_restart(saved_state):
    cleaning.session_for(DS, "prj_link")
    cleaning.decide(cleaning.session_for(DS, "prj_link"), [(cleaning.session_for(DS, "prj_link").steps[0].id,
                                                           "approved")])
    matching.session_for("prj_link", DS, REF)
    _restart()
    with public.get_clean_dataset("prj_link").open(encoding="utf-8") as f:
        assert "hospital_id" in f.readline()


def test_a_project_with_nothing_saved_still_gets_none(saved_state):
    _restart()
    assert public.get_clean_dataset("prj_nothing") is None and public.get_summary("prj_nothing") is None


# ------------------------------------------------------------------ 2. answered while not in memory
def _answer(request_id: str, decision: str) -> None:
    """What core does: store the answer, then call the module's handler."""
    stubs._APPROVALS[request_id].decision = decision


def test_cleaning_answer_from_the_approvals_list_survives_a_restart(saved_state):
    session = cleaning.session_for(DS, "prj_answer")
    step = next(s for s in session.steps if s.kind == "ambiguous")
    rid, ambiguous = step.request_id, sum(s.kind == "ambiguous" for s in session.steps)
    _restart()
    _answer(rid, "approved")
    request = type("R", (), {"id": rid, "status": "approved",
                             "scope": type("S", (), {"project_id": "prj_answer"})()})()
    approvals_bridge.on_cleaning_decided(request, {"dataset_id": DS, "operation_id": step.id})
    again = cleaning.session_for(DS, "prj_answer")
    mine = next(s for s in again.steps if s.id == step.id)
    assert mine.decision == "approved" and mine.request_id == rid   # kept, same question
    assert len(_open("prj_answer", "data.cleaning")) == ambiguous - 1   # it does not come back


def test_open_cleaning_questions_are_reused_not_duplicated(saved_state):
    session = cleaning.session_for(DS, "prj_reuse")
    ids = {s.id: s.request_id for s in session.steps if s.kind == "ambiguous"}
    _restart()
    again = cleaning.session_for(DS, "prj_reuse")
    assert {s.id: s.request_id for s in again.steps if s.kind == "ambiguous"} == ids


def test_match_answer_from_the_approvals_list_survives_a_restart(saved_state):
    link = matching.session_for("prj_m", DS, REF)
    review = next(m for m in link.matches if m.status == "needs_review")
    rid, count = link.requests[review.id], sum(m.status == "needs_review" for m in link.matches)
    _restart()
    _answer(rid, "accepted")
    request = type("R", (), {"id": rid, "status": "approved",
                             "scope": type("S", (), {"project_id": "prj_m"})()})()
    approvals_bridge.on_match_decided(request, {"match_id": review.id, "left_dataset_id": DS,
                                                "right_dataset_id": REF})
    again = matching.session_for("prj_m", DS, REF)
    assert next(m for m in again.matches if m.id == review.id).status == "accepted"
    assert again.requests[review.id] == rid
    assert len(_open("prj_m", "data.matching")) == count - 1


def test_with_core_the_answer_is_kept_after_a_restart(core_db, saved_state):
    pytest.importorskip("sqlmodel")
    from app.core import approvals as core_approvals
    from app.modules.data import router  # noqa: F401 — registers the approval handlers

    project = core_db("prj_core_restart", demo="A")
    session = cleaning.session_for(DS, project)
    step = next(s for s in session.steps if s.kind == "ambiguous")
    ambiguous = sum(s.kind == "ambiguous" for s in session.steps)
    _restart(keep_requests=False)   # a real restart: only core remembers the questions
    core_approvals.decide(step.request_id, "approved")
    again = cleaning.session_for(DS, project)
    assert next(s for s in again.steps if s.id == step.id).decision == "approved"
    pending = [r for r in core_approvals.list_requests(project_id=project, status="pending")
               if r.agent == "cleaning"]
    assert len(pending) == ambiguous - 1
