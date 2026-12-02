"""Shared release 0.1 sync: stubs.emit records AgentEvent objects from app.schemas.common."""
from app.modules.data import stubs


def test_emit_returns_a_contract_agent_event():
    stubs.EVENTS.clear()
    event = stubs.emit("p1", "profiling", "profiling finished", score=91.0)
    wire = event.model_dump(by_alias=True)
    assert wire["agent"] == "profiling" and wire["scope"]["projectId"] == "p1"
    assert wire["action"] == "profiling_finished" and wire["status"] == "succeeded" and wire["simulated"] is True
    assert "score=91.0" in wire["message"]
    assert stubs.EVENTS[0] is event


def test_schemas_use_the_shared_base():
    from app.modules.data import schemas
    from app.schemas.common import ApiSuccess, CamelModel

    assert schemas.Model is CamelModel and schemas.ApiSuccess is ApiSuccess
