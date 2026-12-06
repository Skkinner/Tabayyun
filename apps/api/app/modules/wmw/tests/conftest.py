"""Shared fixtures for Watch Me Work tests: in-memory DB and a FastAPI client."""

import os

os.environ.setdefault("LLM_MODE", "mock")
os.environ.setdefault("WMW_SANDBOX", "off")  # router tests use the simulated runs; real runs opt in
os.environ.setdefault("WMW_UI_DETECTOR", "off")  # OmniParser weights are local only; detector tests opt in

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.modules.wmw import stubs
from app.modules.wmw.agents import opportunities as _opps  # noqa: F401  (registers table)
from app.modules.wmw.router import router
from app.modules.wmw.services import analyses as _analyses  # noqa: F401  (registers table)
from app.modules.wmw.services import inputs as _inputs  # noqa: F401  (registers table)
from app.modules.wmw.services import lab as _lab  # noqa: F401  (registers table)
from app.modules.wmw.services import scripts as _scripts  # noqa: F401
from app.modules.wmw.services import workflows as _workflows  # noqa: F401


@pytest.fixture(autouse=True)
def _events_not_persisted(monkeypatch):
    """Module events still reach live subscribers, but tests don't write to the platform DB."""
    from app.core import events as core_events

    def publish_only(event, session=None):
        core_events.publish(event)
        return event

    monkeypatch.setattr(core_events, "emit", publish_only)


@pytest.fixture
def engine():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(eng)
    return eng


@pytest.fixture
def session(engine):
    with Session(engine) as s:
        yield s


@pytest.fixture
def client(engine, tmp_path, monkeypatch):
    monkeypatch.setenv("WMW_STORAGE_DIR", str(tmp_path / "storage"))
    app = FastAPI()
    app.include_router(router)

    def _session():
        with Session(engine) as s:
            yield s

    app.dependency_overrides[stubs.get_session] = _session
    return TestClient(app)
