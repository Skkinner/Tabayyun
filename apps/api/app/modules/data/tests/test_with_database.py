"""Fahad's review item 2: the data module against a real database (core tables created, one project).

The other module tests run with an empty in-memory database (conftest), so every core call falls
back to memory. Here the tables exist, so uploads go to core storage, approvals to core.approvals
and events to core.events, the same code paths as the running app. SQLite file database: the same
SQLModel code as PostgreSQL in Docker.
"""
from __future__ import annotations

import pytest

fastapi = pytest.importorskip("fastapi")
sqlmodel = pytest.importorskip("sqlmodel")

from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import Session, select  # noqa: E402

from app.modules.data import router as data_router  # noqa: E402
from app.modules.data import stubs  # noqa: E402
from app.modules.data.services import cleaning, matching, profiling  # noqa: E402

PROJECT = "prj_db_test"
CSV = "visit_date,region,er_visits,supervisor_mobile\n2024-06-15,Makkah,12,+966551234567\n" \
      "2024-06-16,مكه المكرمه,١٣,+966551234568\n".encode()


@pytest.fixture()
def db(tmp_path):
    from app.core.config import get_settings
    from app.core.db import ProjectRow, create_all, get_engine

    files_before = dict(profiling.DATASET_FILES)
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'talia.db').as_posix()}")
        mp.setenv("STORAGE_DIR", str(tmp_path / "storage"))
        get_settings.cache_clear()
        get_engine.cache_clear()
        create_all()
        with Session(get_engine()) as s:
            s.add(ProjectRow(id=PROJECT, name="DB test", organization="MoH", industry="health",
                             initial_problem="ER crowding", desired_outcome="forecast",
                             status="data_preparation", current_stage="data",
                             stages={"data": "in_progress"}))
            s.commit()
        cleaning.reset()
        matching.reset()
        data_router.UPLOADS.clear()
        stubs._APPROVALS.clear()
        app = fastapi.FastAPI()
        app.include_router(data_router.router, prefix="/api")
        yield TestClient(app), get_engine()
        get_engine().dispose()
    get_settings.cache_clear()
    get_engine.cache_clear()
    cleaning.reset()
    matching.reset()
    data_router.UPLOADS.clear()
    profiling.DATASET_FILES.clear()
    profiling.DATASET_FILES.update(files_before)


def test_upload_goes_to_core_storage_and_survives_a_restart(db):
    from app.core.db import StoredFile

    client, engine = db
    upload = {"file": ("visits.csv", CSV, "text/csv")}
    r = client.post(f"/api/projects/{PROJECT}/datasets", files=upload)
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data["rowCount"] == 2 and data["origin"] == "computed"
    mobile = next(c for c in data["schema"]["columns"] if c["name"] == "supervisor_mobile")
    assert mobile["pii"] == "phone" and mobile["sample"] == ["•••", "•••"]   # badged, never sampled
    with Session(engine) as s:
        row = s.get(StoredFile, data["id"])
        assert row is not None and row.project_id == PROJECT and row.owner_module == "data"

    # "restart": the in-memory lists are gone, the file is found again in core storage
    data_router.UPLOADS.clear()
    profiling.DATASET_FILES.pop(data["id"], None)
    listed = client.get(f"/api/projects/{PROJECT}/datasets").json()["data"]
    assert data["id"] in [d["id"] for d in listed]
    quality = client.get(f"/api/datasets/{data['id']}/quality?projectId={PROJECT}").json()
    assert quality["ok"] and quality["origin"] == "computed"


def test_pdf_table_survives_a_restart(db):
    from pathlib import Path

    samples = Path(__file__).resolve().parents[1] / "fixtures" / "samples"
    client, _ = db
    upload = {"file": ("moh.pdf", (samples / "moh_style_table.pdf").read_bytes(), "application/pdf")}
    data = client.post(f"/api/projects/{PROJECT}/datasets", files=upload).json()["data"]
    assert data["rowCount"] == 21
    data_router.UPLOADS.clear()
    profiling.DATASET_FILES.pop(data["id"], None)
    quality = client.get(f"/api/datasets/{data['id']}/quality?projectId={PROJECT}").json()
    assert quality["ok"] and quality["data"]["rows"] == 21   # the kept table, found through core storage


def test_cleaning_approvals_live_in_core_both_ways(db):
    from app.core import approvals as core_approvals

    client, _ = db
    body = client.get(f"/api/datasets/ds_er_visits/cleaning?projectId={PROJECT}").json()["data"]
    ambiguous = [op for op in body["operations"] if op["kind"] == "ambiguous"]
    pending = core_approvals.list_requests(project_id=PROJECT, status="pending")
    assert ambiguous and len([p for p in pending if p.agent == "cleaning"]) == len(ambiguous)

    # decided on the data page → core shows it
    first, second = ambiguous[0], ambiguous[1]
    client.post(f"/api/datasets/ds_er_visits/cleaning/decisions?projectId={PROJECT}",
                json=[{"operationId": first["id"], "decision": "approved"}])
    session = cleaning.session_for("ds_er_visits", PROJECT)
    step = next(s for s in session.steps if s.id == first["id"])
    assert core_approvals.get(step.request_id).status == "approved"

    # decided from the approvals API → the cleaning session follows (on_decide handler)
    other = next(s for s in session.steps if s.id == second["id"])
    core_approvals.decide(other.request_id, "rejected")
    after = client.get(f"/api/datasets/ds_er_visits/cleaning?projectId={PROJECT}").json()["data"]
    assert next(op for op in after["operations"] if op["id"] == second["id"])["decision"] == "rejected"


def test_matching_approvals_and_events_in_core(db):
    from app.core import approvals as core_approvals
    from app.core.db import AgentEventRow

    client, engine = db
    body = {"leftDatasetId": "ds_er_visits", "rightDatasetId": "ds_hospitals"}
    result = client.post(f"/api/projects/{PROJECT}/integration", json=body).json()["data"]
    review = [m for m in result["matches"] if m["status"] == "needs_review"]
    pending = [p for p in core_approvals.list_requests(project_id=PROJECT, status="pending")
               if p.agent == "matching"]
    assert review and len(pending) == len(review)

    # one decision from the approvals API reaches the matching session
    session = matching.session_for(PROJECT, "ds_er_visits", "ds_hospitals")
    match_id = review[0]["id"]
    core_approvals.decide(session.requests[match_id], "approved")
    again = client.post(f"/api/projects/{PROJECT}/integration", json=body).json()["data"]
    assert next(m for m in again["matches"] if m["id"] == match_id)["status"] == "accepted"

    # skip and the way back are kept on the session
    url = f"/api/projects/{PROJECT}/integration"
    assert client.post(url, json={**body, "skip": True}).json()["data"]["skipped"]
    assert not client.post(url, json={**body, "resume": True}).json()["data"]["skipped"]

    # the project's activity drawer has the module's events, none marked simulated
    with Session(engine) as s:
        rows = s.exec(select(AgentEventRow).where(AgentEventRow.project_id == PROJECT)).all()
    agents = {r.agent for r in rows}
    assert {"cleaning", "matching"} <= agents
    assert not any(r.simulated for r in rows if r.agent in ("cleaning", "matching", "profiling"))
