import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import create_engine

os.environ["LLM_MODE"] = "mock"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
from app.modules.discovery import core_bridge, stubs
from app.modules.discovery.router import router
from app.modules.discovery.services import feasibility

FAST_MODELS = "naive_seasonal,linear_regression,gradient_boosting,xgboost"


@pytest.fixture(autouse=True)
def fresh_state(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MODE", "mock")
    monkeypatch.setenv("DISCOVERY_MODELS", FAST_MODELS)
    core_bridge.use_engine(create_engine("sqlite:///" + str(tmp_path / "test.db")))
    stubs.reset_replay()
    stubs.EVENTS.clear()
    stubs.APPROVALS.clear()
    stubs.PROJECTS.clear()
    feasibility.MODEL_CACHE.clear()
    yield


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)
