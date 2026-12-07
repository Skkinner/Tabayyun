"""WBS 5.4.1 — Watch Me Work events reach the platform event bus (persisted + SSE stream).

The analysis page's progress bar and the activity drawer read app.core.events; the module's
emit() must publish there and must never fail the agent if publishing does.
"""

from app.core import events as core_events
from app.modules.wmw import stubs
from app.schemas.common import AgentEvent


def test_emit_publishes_an_agent_event_on_the_core_bus(monkeypatch):
    seen: list[AgentEvent] = []
    monkeypatch.setattr(core_events, "emit", lambda e, session=None: seen.append(e) or e)
    stubs.emit(
        {
            "agent": "workflow_analysis",
            "scope": {"workflowId": "wf_1"},
            "action": "Read the description: 6 steps",
            "status": "succeeded",
            "progress": 0.3,
        }
    )
    assert len(seen) == 1
    e = seen[0]
    assert isinstance(e, AgentEvent)
    assert (e.agent, e.scope.workflow_id, e.progress, e.status) == (
        "workflow_analysis",
        "wf_1",
        0.3,
        "succeeded",
    )
    assert e.id.startswith("evt") and e.at


def test_a_failing_bus_never_fails_the_agent(monkeypatch):
    def boom(e, session=None):
        raise RuntimeError("bus down")

    monkeypatch.setattr(core_events, "emit", boom)
    stubs.EVENTS.clear()
    event = {"agent": "automation", "scope": {"workflowId": "wf_1"}, "action": "x", "status": "running"}
    out = stubs.emit(event)
    assert out["action"] == "x" and stubs.EVENTS[-1] is out


def test_analysis_progress_is_streamed_to_subscribers(client):
    import asyncio

    from .test_router import inputs, new_workflow

    wid = new_workflow(client)
    client.post(f"/api/workflows/{wid}/inputs", json=inputs(wid))

    async def collect() -> list[AgentEvent]:
        sub = core_events.register(None, wid)
        try:
            await asyncio.to_thread(client.post, f"/api/workflows/{wid}/analyze")
            got = []
            while not sub.queue.empty():
                got.append(sub.queue.get_nowait())
            return got
        finally:
            core_events.unregister(sub)

    got = asyncio.run(collect())
    assert any(e.agent == "workflow_analysis" and e.scope.workflow_id == wid for e in got)
