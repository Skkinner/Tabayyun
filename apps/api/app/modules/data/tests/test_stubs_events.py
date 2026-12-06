"""Shared release 0.1 sync: stubs.emit records AgentEvent objects from app.schemas.common."""
from app.modules.data import stubs


def test_emit_returns_a_contract_agent_event():
    stubs.EVENTS.clear()
    event = stubs.emit("p1", "profiling", "profiling finished", score=91.0)
    wire = event.model_dump(by_alias=True)
    assert wire["agent"] == "profiling" and wire["scope"]["projectId"] == "p1"
    assert wire["action"] == "profiling_finished" and wire["status"] == "succeeded"
    assert wire["simulated"] is False   # computed results are not simulated
    assert "score=91.0" in wire["message"]
    assert stubs.EVENTS[0] is event
    assert stubs.emit("p1", "cleaning", "demo", simulated=True).simulated is True


def test_schemas_use_the_shared_base():
    from app.modules.data import schemas
    from app.schemas.common import ApiSuccess, CamelModel

    assert schemas.Model is CamelModel and schemas.ApiSuccess is ApiSuccess


def test_profiling_events_go_to_the_project_not_the_dataset():
    from app.modules.data.services import profiling

    stubs.EVENTS.clear()
    profiling.profile("ds_er_visits", "prj_events")
    scopes = {e.scope.project_id for e in stubs.EVENTS if e.agent == "profiling"}
    assert scopes == {"prj_events"}
    stubs.EVENTS.clear()
    profiling.profile("ds_er_visits")   # internal re-score: no events for a project nobody opened
    assert not [e for e in stubs.EVENTS if e.agent == "profiling"]
