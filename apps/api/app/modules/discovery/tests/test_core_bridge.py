from enum import StrEnum

from app.modules.discovery import core_bridge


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
