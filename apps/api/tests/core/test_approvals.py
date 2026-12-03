# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_approvals.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: Core backend test placeholder: create → decide → module callback; idempotent decide.
#
# Responsibilities:
#   - create → decide → module callback; idempotent decide.
#
# Implementation Steps:
#   1. Write pytest tests using the shared fixtures in conftest.py.
#   2. Run in CI with ruff.
#
# Required Technologies:
#   - pytest
#   - FastAPI TestClient
#
# Expected Interfaces:
#   - pytest test functions only.
#
# Dependencies:
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - No live LLM calls in CI (mock mode).
#
# Acceptance Criteria:
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#
# Testing Instructions:
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""WBS 1.2.4: create → decide → module callback, idempotent decide, events, validation, cascade."""

import pytest

from app.core import approvals, events
from app.routers import events as events_router
from app.schemas.common import ApiSuccess, HumanApprovalRequest

NEW_PROJECT = {
    "name": "Hajj season ER demand",
    "organization": "Makkah Health Cluster",
    "industry": "Healthcare",
    "initialProblem": "Emergency rooms are overcrowded during Hajj.",
    "desiredOutcome": "Forecast daily ER visits per hospital two weeks ahead.",
}
OPTIONS = [
    {"value": "missing", "label": "Treat as missing"},
    {"value": "zero", "label": "Keep as zero"},
]
HANDLER = "test.cleaning.ambiguous"


def make_project(client) -> str:
    return client.post("/api/projects", json=NEW_PROJECT).json()["data"]["id"]


@pytest.fixture
def calls():
    received: list[tuple[HumanApprovalRequest, dict]] = []
    approvals.register_handler(HANDLER, lambda req, ctx: received.append((req, ctx)))
    yield received
    approvals.unregister_handler(HANDLER)


def ask(project_id: str | None, **overrides) -> HumanApprovalRequest:
    kwargs = {
        "agent": "cleaning",
        "title": "Ambiguous zeros",
        "question": "Does 0 in staff_on_shift mean zero staff or missing? Affects 27 rows.",
        "options": OPTIONS,
        "project_id": project_id,
        "on_decide": HANDLER,
        "context": {"column": "staff_on_shift", "rows": 27},
    }
    return approvals.create_request(**{**kwargs, **overrides})


def decide(client, request_id: str, **body):
    return client.post(f"/api/approvals/{request_id}/decide", json=body)


def event_log(client, pid: str) -> list[dict]:
    return client.get("/api/events", params={"projectId": pid}).json()["data"]


# ── Create / list ────────────────────────────────────────────────────────────


def test_create_persists_and_emits_awaiting_approval(client, calls):
    pid = make_project(client)
    req = ask(pid)
    assert req.status == "pending" and req.id.startswith("apr_")

    [event] = event_log(client, pid)
    assert event["status"] == "awaiting_approval"
    assert event["approvalRequestId"] == req.id
    assert event["agent"] == "cleaning" and event["message"] == req.question

    body = client.get(f"/api/approvals/{req.id}").json()
    ApiSuccess[HumanApprovalRequest].model_validate(body)
    assert body["data"]["options"] == OPTIONS
    assert "answer" not in body["data"] and "decidedAt" not in body["data"]
    assert "onDecide" not in body["data"] and "context" not in body["data"]  # internal only
    assert calls == []


def test_list_filters(client, calls):
    a, b = make_project(client), make_project(client)
    first = ask(a)
    second = ask(b)
    wf = ask(None, workflow_id="wf_1", agent="automation")
    client.post(f"/api/approvals/{first.id}/decide", json={"status": "answered", "answer": "zero"})

    def ids(**params):
        return [r["id"] for r in client.get("/api/approvals", params=params).json()["data"]]

    assert ids() == [wf.id, second.id, first.id]  # newest first
    assert ids(status="pending") == [wf.id, second.id]
    assert ids(projectId=a) == [first.id]
    assert ids(workflowId="wf_1") == [wf.id]
    assert client.get("/api/approvals", params={"status": "nope"}).status_code == 422


def test_create_via_api(client):
    pid = make_project(client)
    response = client.post(
        "/api/approvals",
        json={
            "agent": "discovery",
            "scope": {"projectId": pid},
            "title": "Approve problem statement",
            "question": "Is v2 of the problem statement right?",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["data"]["status"] == "pending"
    assert response.json()["data"]["options"] == []


@pytest.mark.parametrize(
    "overrides",
    [
        {"_no_scope": True},  # no scope
        {"workflow_id": "wf_1"},  # both scopes
        {"title": "   "},
        {"options": [{"value": "a", "label": "A"}, {"value": "a", "label": "Again"}]},
    ],
)
def test_invalid_create_is_validation(client, overrides):
    pid = make_project(client)
    with pytest.raises(approvals.AppError) as exc:
        if overrides.pop("_no_scope", False):
            ask(None, **overrides)
        else:
            ask(pid, **overrides)
    assert exc.value.code == "VALIDATION"


def test_create_for_unknown_project_is_not_found(client):
    response = client.post(
        "/api/approvals",
        json={"agent": "discovery", "scope": {"projectId": "prj_missing"}, "title": "t", "question": "q"},
    )
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


# ── Decide ───────────────────────────────────────────────────────────────────


def test_decide_persists_and_calls_the_module_back(client, calls):
    pid = make_project(client)
    req = ask(pid)

    response = decide(client, req.id, status="answered", answer="missing")
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["status"] == "answered" and data["answer"] == "missing"
    assert data["decidedAt"].endswith("Z")

    [(called_with, context)] = calls
    assert called_with.id == req.id and called_with.answer == "missing"
    assert context == {"column": "staff_on_shift", "rows": 27}

    assert client.get(f"/api/approvals/{req.id}").json()["data"] == data  # persisted
    assert [e["status"] for e in event_log(client, pid)] == ["awaiting_approval", "succeeded"]


def test_decide_is_idempotent_for_the_same_decision(client, calls):
    pid = make_project(client)
    req = ask(pid)
    first = decide(client, req.id, status="approved").json()["data"]
    again = decide(client, req.id, status="approved")
    assert again.status_code == 200 and again.json()["data"] == first
    assert len(calls) == 1  # the module is resumed once

    conflict = decide(client, req.id, status="rejected")
    assert conflict.status_code == 409
    assert conflict.json()["error"]["code"] == "VALIDATION"
    assert conflict.json()["error"]["details"] == {"status": "approved"}


@pytest.mark.parametrize(
    "body",
    [
        {"status": "answered"},  # no answer
        {"status": "answered", "answer": "  "},
        {"status": "answered", "answer": "maybe"},  # not an option
        {"status": "pending"},
        {"status": "approved", "extra": 1},
    ],
)
def test_invalid_decision_is_validation(client, calls, body):
    pid = make_project(client)
    req = ask(pid)
    response = decide(client, req.id, **body)
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "VALIDATION"
    assert client.get(f"/api/approvals/{req.id}").json()["data"]["status"] == "pending"
    assert calls == []


def test_free_text_answer_when_there_are_no_options(client, calls):
    pid = make_project(client)
    req = ask(pid, options=[])
    data = decide(client, req.id, status="answered", answer=" 120 per day ").json()["data"]
    assert data["answer"] == "120 per day"


def test_handler_failure_keeps_the_decision_and_emits_failed(client):
    def boom(_req, _ctx):
        raise RuntimeError("module crashed")

    approvals.register_handler("test.boom", boom)
    try:
        pid = make_project(client)
        req = ask(pid, on_decide="test.boom")
        response = decide(client, req.id, status="rejected")
    finally:
        approvals.unregister_handler("test.boom")

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "rejected"
    log = event_log(client, pid)
    assert [e["status"] for e in log] == ["awaiting_approval", "warning", "failed"]
    assert "module crashed" not in log[-1]["message"]


def test_missing_handler_emits_failed(client):
    pid = make_project(client)
    req = ask(pid, on_decide="nobody.listens")
    assert decide(client, req.id, status="approved").status_code == 200
    assert event_log(client, pid)[-1]["status"] == "failed"


def test_unknown_request_is_not_found(client):
    response = decide(client, "apr_missing", status="approved")
    assert response.status_code == 404
    assert client.get("/api/approvals/apr_missing").status_code == 404


def test_deleting_a_project_deletes_its_approvals(client, calls):
    pid = make_project(client)
    ask(pid)
    client.delete(f"/api/projects/{pid}")
    assert client.get("/api/approvals").json()["data"] == []


def test_decision_shows_up_in_the_event_stream(client, calls, monkeypatch):
    """End to end: the UI decides over HTTP and the activity drawer's stream shows it."""
    import threading
    import time

    monkeypatch.setattr(events_router, "MAX_STREAM_SECONDS", 1.0)
    pid = make_project(client)
    req = ask(pid)

    def decide_when_subscribed():
        deadline = time.monotonic() + 3
        while events.subscriber_count() == 0 and time.monotonic() < deadline:
            time.sleep(0.01)
        approvals.decide(req.id, "answered", "zero")

    thread = threading.Thread(target=decide_when_subscribed, daemon=True)
    thread.start()
    with client.stream("GET", "/api/events/stream", params={"projectId": pid}) as response:
        body = response.read().decode()
    thread.join()

    assert f'"approvalRequestId":"{req.id}"' in body
    assert '"status":"succeeded"' in body
    assert calls and calls[0][0].answer == "zero"
