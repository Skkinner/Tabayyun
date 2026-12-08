from enum import StrEnum

from app.modules.discovery import core_bridge, stubs
from app.modules.discovery.tests.fakes import store_core_project


class Mode(StrEnum):
    live = "live"
    mock = "mock"


class FakeSettings:
    def __init__(self, mode):
        self.llm_mode = mode


def test_mode_comes_from_core_settings_when_env_is_empty(monkeypatch):
    monkeypatch.delenv("LLM_MODE", raising=False)
    monkeypatch.setattr(core_bridge, "core_get_settings", lambda: FakeSettings("live"))
    assert core_bridge.is_live()


def test_mode_reads_enum_settings(monkeypatch):
    monkeypatch.delenv("LLM_MODE", raising=False)
    monkeypatch.setattr(core_bridge, "core_get_settings", lambda: FakeSettings(Mode.live))
    assert core_bridge.llm_mode() == "live"


def test_environment_wins_over_settings(monkeypatch):
    monkeypatch.setenv("LLM_MODE", "mock")
    monkeypatch.setattr(core_bridge, "core_get_settings", lambda: FakeSettings("live"))
    assert not core_bridge.is_live()


def test_mock_when_nothing_is_set(monkeypatch):
    monkeypatch.delenv("LLM_MODE", raising=False)
    monkeypatch.setattr(core_bridge, "core_get_settings", None)
    assert core_bridge.llm_mode() == "mock"


def test_broken_settings_fall_back_to_mock(monkeypatch):
    def broken():
        raise RuntimeError("settings failed")

    monkeypatch.delenv("LLM_MODE", raising=False)
    monkeypatch.setattr(core_bridge, "core_get_settings", broken)
    assert core_bridge.llm_mode() == "mock"


class FakeCoreRequest:
    def __init__(self, request_id):
        self.id = request_id


def test_approval_request_uses_core_with_project_id(monkeypatch):
    calls = []

    def fake_create(**kwargs):
        calls.append(kwargs)
        return FakeCoreRequest("apr_core")

    monkeypatch.setattr(core_bridge, "core_create_request", fake_create)
    request_id = core_bridge.request_approval(
        "prj_1", "Title", "Question?", [], "discovery.problem.approve"
    )
    assert request_id == "apr_core"
    assert calls[0]["project_id"] == "prj_1"
    assert "scope" not in calls[0]
    assert calls[0]["context"] == {"projectId": "prj_1"}
    assert calls[0]["on_decide"] == "discovery.problem.approve"
    assert stubs.APPROVALS == {}


def test_approval_request_falls_back_when_core_refuses(monkeypatch):
    def refuse(**kwargs):
        raise RuntimeError("project not found")

    monkeypatch.setattr(core_bridge, "core_create_request", refuse)
    request_id = core_bridge.request_approval("proj_demo_a", "Title", "Question?", [], None)
    assert request_id in stubs.APPROVALS
    assert stubs.APPROVALS[request_id]["context"] == {"projectId": "proj_demo_a"}


def test_core_requests_are_decided_by_core(monkeypatch):
    calls = []

    def fake_decide(request_id, status):
        calls.append((request_id, status))

    monkeypatch.setattr(core_bridge, "core_decide", fake_decide)
    core_bridge.decide_approval("apr_core", "approved")
    assert calls == [("apr_core", "approved")]


def test_stub_handlers_get_request_and_context():
    received = []

    def handler(request, context):
        received.append(context)

    core_bridge.register_approval_handler("test.discovery.handler", handler)
    request_id = core_bridge.request_approval(
        "proj_demo_a", "Title", "Question?", [], "test.discovery.handler"
    )
    core_bridge.decide_approval(request_id, "approved")
    assert received == [{"projectId": "proj_demo_a"}]


def test_after_a_restart_the_project_is_read_from_the_core_database():
    store_core_project("prj_restart", "A")
    stubs.PROJECTS.clear()
    project = core_bridge.get_project("prj_restart")
    assert project["demo"] == "A"
    assert project["name"] == "Hajj ER demand"
    assert project["initialProblem"] == "Emergency rooms are overcrowded during Hajj"


def test_the_core_database_wins_over_memory_but_memory_extras_are_kept():
    store_core_project("prj_both", "C")
    stubs.save_project({"id": "prj_both", "demo": None, "extra": "from the request"})
    project = core_bridge.get_project("prj_both")
    assert project["demo"] == "C"
    assert project["extra"] == "from the request"


def test_a_project_only_in_memory_still_works():
    stubs.save_project({"id": "prj_memory", "demo": "A"})
    assert core_bridge.get_project("prj_memory")["demo"] == "A"
    assert core_bridge.get_project("prj_missing") is None
