# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_events_sse.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.4 Agent event bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Implemented — WBS 1.2.4 (Thu 3 Dec)
#
# Purpose: Core backend test placeholder: emit → stream within 1 s; scope filtering.
#
# Responsibilities:
#   - emit → stream within 1 s; scope filtering.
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

"""WBS 1.2.4: emit → stream within 1 s, scope filtering, heartbeats, Last-Event-ID replay, history.

Starlette's TestClient returns a response only once the app finishes it, so TestClient streaming
tests shorten the stream's lifetime and emit from a helper thread while it is open. The latency
test runs a real uvicorn server, because that is the only way to time delivery end to end.
"""

import socket
import threading
import time
from collections.abc import Iterator

import httpx
import pytest
import uvicorn

from app.core import events
from app.routers import events as events_router

NEW_PROJECT = {
    "name": "Hajj season ER demand",
    "organization": "Makkah Health Cluster",
    "industry": "Healthcare",
    "initialProblem": "Emergency rooms are overcrowded during Hajj.",
    "desiredOutcome": "Forecast daily ER visits per hospital two weeks ahead.",
}


def make_project(client) -> str:
    return client.post("/api/projects", json=NEW_PROJECT).json()["data"]["id"]


def wait_for_subscribers(count: int = 1, timeout: float = 3.0) -> None:
    deadline = time.monotonic() + timeout
    while events.subscriber_count() < count:
        assert time.monotonic() < deadline, "the stream never subscribed"
        time.sleep(0.01)


def emit_when_subscribed(*to_emit, count: int = 1) -> threading.Thread:
    def run() -> None:
        wait_for_subscribers(count)
        for event in to_emit:
            events.emit(event)

    thread = threading.Thread(target=run, daemon=True)
    thread.start()
    return thread


def frames(body: str) -> list[str]:
    return [f for f in body.split("\n\n") if f.strip()]


def data_frames(body: str) -> list[dict]:
    import json

    return [
        json.loads(line[len("data: ") :])
        for frame in frames(body)
        for line in frame.splitlines()
        if line.startswith("data: ")
    ]


@pytest.fixture
def short_stream(monkeypatch):
    monkeypatch.setattr(events_router, "MAX_STREAM_SECONDS", 1.0)
    monkeypatch.setattr(events_router, "HEARTBEAT_SECONDS", 0.3)


# ── emit / history ───────────────────────────────────────────────────────────


def test_emit_persists_and_history_filters_by_scope(client):
    a, b = make_project(client), make_project(client)
    first = events.emit(events.new_event("profiling", "Profiling visits.csv", "running", project_id=a))
    events.emit(events.new_event("cleaning", "Cleaning", "queued", project_id=b))
    events.emit(events.new_event("workflow_analysis", "Keyframes", "running", workflow_id="wf_1"))
    last = events.emit(
        events.new_event(
            "profiling",
            "Profile ready",
            "succeeded",
            project_id=a,
            progress=1.0,
            artifact={"label": "Profile", "href": f"/projects/{a}/quality"},
        )
    )

    body = client.get("/api/events", params={"projectId": a}).json()
    assert body["ok"] is True and body["origin"] == "computed"
    assert [e["id"] for e in body["data"]] == [first.id, last.id]  # oldest first
    assert body["data"][1]["artifact"] == {"label": "Profile", "href": f"/projects/{a}/quality"}
    assert body["data"][0]["scope"] == {"projectId": a}
    assert "progress" not in body["data"][0]  # optional fields omitted, never null

    wf = client.get("/api/events", params={"workflowId": "wf_1"}).json()["data"]
    assert [e["action"] for e in wf] == ["Keyframes"]
    assert len(client.get("/api/events").json()["data"]) == 4
    assert len(client.get("/api/events", params={"limit": 2}).json()["data"]) == 2


def test_emit_never_raises_into_the_agent(client):
    # Unknown project → foreign-key violation on insert; the event is still published.
    event = events.new_event("discovery", "Interview", "running", project_id="prj_missing")
    assert events.emit(event) is event
    assert client.get("/api/events").json()["data"] == []


def test_deleting_a_project_deletes_its_events(client):
    pid = make_project(client)
    events.emit(events.new_event("discovery", "Interview", "running", project_id=pid))
    client.delete(f"/api/projects/{pid}")
    assert client.get("/api/events").json()["data"] == []


def test_new_event_matches_contract():
    event = events.new_event("matching", "Matching", "warning", project_id="prj_1", simulated=True)
    dumped = event.model_dump(by_alias=True, exclude_none=True)
    assert dumped["id"].startswith("evt_") and dumped["at"].endswith("Z")
    assert dumped["simulated"] is True and dumped["scope"] == {"projectId": "prj_1"}


# ── SSE through TestClient ───────────────────────────────────────────────────


def test_stream_delivers_scoped_events_with_heartbeats(client, short_stream):
    a, b = make_project(client), make_project(client)
    mine = events.new_event("cleaning", "Converted 312 Hijri dates", "succeeded", project_id=a)
    other = events.new_event("cleaning", "Other project", "running", project_id=b)
    emitter = emit_when_subscribed(other, mine)

    with client.stream("GET", "/api/events/stream", params={"projectId": a}) as response:
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        assert response.headers["cache-control"] == "no-cache"
        body = response.read().decode()
    emitter.join()

    assert body.startswith("retry: 3000\n: connected\n\n")
    assert data_frames(body) == [mine.model_dump(by_alias=True, exclude_none=True, mode="json")]
    assert f"id: {mine.id}\n" in body
    assert ": ping" in body
    assert events.subscriber_count() == 0  # unsubscribed when the stream ended


def test_stream_without_scope_gets_everything(client, short_stream):
    pid = make_project(client)
    e1 = events.new_event("discovery", "Interview", "running", project_id=pid)
    e2 = events.new_event("automation", "Script run", "running", workflow_id="wf_7")
    emitter = emit_when_subscribed(e1, e2)
    with client.stream("GET", "/api/events/stream") as response:
        body = response.read().decode()
    emitter.join()
    assert [d["id"] for d in data_frames(body)] == [e1.id, e2.id]


def test_reconnect_replays_missed_events(client, monkeypatch):
    monkeypatch.setattr(events_router, "MAX_STREAM_SECONDS", 0.3)
    pid = make_project(client)
    seen, missed1, missed2 = (
        events.emit(events.new_event("profiling", f"Step {i}", "running", project_id=pid)) for i in range(3)
    )
    events.emit(events.new_event("profiling", "Elsewhere", "running", workflow_id="wf_x"))

    with client.stream(
        "GET", "/api/events/stream", params={"projectId": pid}, headers={"Last-Event-ID": seen.id}
    ) as response:
        body = response.read().decode()
    assert [d["id"] for d in data_frames(body)] == [missed1.id, missed2.id]


def test_last_event_id_query_param_replays_like_the_header(client, monkeypatch):
    """A client-side reconnect (new EventSource, no custom headers) passes ?lastEventId=."""
    monkeypatch.setattr(events_router, "MAX_STREAM_SECONDS", 0.3)
    pid = make_project(client)
    seen, missed = (
        events.emit(events.new_event("profiling", f"Q {i}", "running", project_id=pid)) for i in range(2)
    )

    params = {"projectId": pid, "lastEventId": seen.id}
    with client.stream("GET", "/api/events/stream", params=params) as response:
        body = response.read().decode()
    assert [d["id"] for d in data_frames(body)] == [missed.id]


# ── Real server: latency and disconnect ──────────────────────────────────────


@pytest.fixture
def live_server(client) -> Iterator[str]:
    """The same app on a real uvicorn server (``client`` already ran create_all)."""
    from app.main import create_app

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(create_app(), log_level="warning", lifespan="off"))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    deadline = time.monotonic() + 5
    while not server.started:
        assert time.monotonic() < deadline, "uvicorn did not start"
        time.sleep(0.02)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        sock.close()


def test_event_reaches_a_live_stream_within_one_second(live_server):
    with httpx.Client(base_url=live_server, timeout=5) as http:
        with http.stream("GET", "/api/events/stream", params={"workflowId": "wf_live"}) as resp:
            lines = resp.iter_lines()
            assert next(lines) == "retry: 3000"
            assert next(lines) == ": connected"
            wait_for_subscribers()

            started = time.monotonic()
            event = events.emit(
                events.new_event("workflow_analysis", "Keyframe 3/14", "running", workflow_id="wf_live")
            )
            data = next(line for line in lines if line.startswith("data: "))
            elapsed = time.monotonic() - started

    assert event.id in data
    assert elapsed < 1.0, f"took {elapsed:.3f}s"

    # Client went away: the subscription is cleaned up.
    deadline = time.monotonic() + 3
    while events.subscriber_count():
        assert time.monotonic() < deadline, "subscriber leaked after disconnect"
        time.sleep(0.05)
