import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlmodel import create_engine

os.environ["LLM_MODE"] = "mock"

from app.modules.discovery import core_bridge, stubs
from app.modules.discovery.router import router


@pytest.fixture(autouse=True)
def fresh_state(tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_MODE", "mock")
    core_bridge.use_engine(create_engine("sqlite:///" + str(tmp_path / "test.db")))
    stubs.reset_replay()
    stubs.EVENTS.clear()
    stubs.APPROVALS.clear()
    stubs.PROJECTS.clear()
    yield


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)
