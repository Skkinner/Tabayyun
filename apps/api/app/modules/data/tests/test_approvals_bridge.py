"""Fahad's review item 5: a decision made from the approvals API reaches cleaning and matching.

The handlers are called the way core.approvals calls them: (request, context).
"""
from types import SimpleNamespace

from app.modules.data.services import approvals_bridge, cleaning, matching


def _request(status: str, request_id: str, project_id: str = "p_bridge"):
    return SimpleNamespace(id=request_id, status=status, scope=SimpleNamespace(project_id=project_id))


def setup_function():
    cleaning.reset()
    matching.reset()


def test_cleaning_decision_from_the_approvals_api():
    session = cleaning.session_for("ds_er_visits", "p_bridge")
    step = next(s for s in session.steps if s.kind == "ambiguous")
    ctx = {"dataset_id": "ds_er_visits", "operation_id": step.id}
    approvals_bridge.on_cleaning_decided(_request("approved", step.request_id), ctx)
    assert step.decision == "approved"
    approvals_bridge.on_cleaning_decided(_request("rejected", step.request_id), ctx)
    assert step.decision == "rejected"
    approvals_bridge.on_cleaning_decided(_request("approved", "apr_old"), ctx)   # stale request: ignored
    approvals_bridge.on_cleaning_decided(_request("answered", step.request_id), ctx)   # not a decision
    assert step.decision == "rejected"
    other = cleaning.session_for("ds_er_visits", "other")   # another project is untouched
    assert next(s for s in other.steps if s.id == step.id).decision == "pending"


def test_match_decision_from_the_approvals_api():
    session = matching.session_for("p_bridge", "ds_er_visits", "ds_hospitals")
    review = next(m for m in session.matches if m.status == "needs_review")
    ctx = {"match_id": review.id, "left_dataset_id": "ds_er_visits", "right_dataset_id": "ds_hospitals"}
    rid = session.requests[review.id]
    approvals_bridge.on_match_decided(_request("approved", rid), ctx)
    assert review.status == "accepted"
    approvals_bridge.on_match_decided(_request("rejected", rid), ctx)
    assert review.status == "rejected"
    approvals_bridge.on_match_decided(_request("approved", "apr_old"), ctx)   # an older run's question
    assert review.status == "rejected"


def test_handler_keys_are_the_ones_the_requests_use():
    assert approvals_bridge.CLEANING == "data.cleaning" and approvals_bridge.MATCHING == "data.matching"
