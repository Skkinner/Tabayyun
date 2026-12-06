import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import create_engine

os.environ["LLM_MODE"] = "mock"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
from app.modules.discovery import core_bridge, data_bridge, stubs
from app.modules.discovery.router import router
from app.modules.discovery.services import feasibility
from app.modules.discovery.tests.fakes import EnvSettings

FAST_MODELS = "naive_seasonal,linear_regression,gradient_boosting,xgboost"


@pytest.fixture(autouse=True)
def fresh_state(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MODE", "mock")
    monkeypatch.setenv("DISCOVERY_MODELS", FAST_MODELS)
    monkeypatch.setenv("DISCOVERY_DOCS_DIR", str(tmp_path / "no_governance_docs"))
    core_bridge.use_engine(create_engine("sqlite:///" + str(tmp_path / "test.db")))
    stubs.reset_replay()
    stubs.EVENTS.clear()
    stubs.APPROVALS.clear()
    stubs.PROJECTS.clear()
    feasibility.MODEL_CACHE.clear()
    monkeypatch.setattr(core_bridge, "core_complete_structured", None)
    monkeypatch.setattr(core_bridge, "core_create_request", None)
    monkeypatch.setattr(core_bridge, "core_decide", None)
    monkeypatch.setattr(core_bridge, "core_emit", None)
    monkeypatch.setattr(data_bridge, "data_get_clean_dataset", None)
    monkeypatch.setattr(data_bridge, "data_get_summary", None)
    monkeypatch.setattr(core_bridge, "core_get_settings", EnvSettings)
    yield


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)
