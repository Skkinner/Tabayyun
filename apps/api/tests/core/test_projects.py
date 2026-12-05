# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_projects.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.1 (Day 2)
#
# Purpose: Core backend test placeholder: Projects CRUD, archive, delete cascade, envelope shape.
#
# Responsibilities:
#   - Projects CRUD, archive, delete cascade, envelope shape.
#
# Implementation Steps:
#   1. Write pytest tests using the shared fixtures in conftest.py.
#   2. Run in CI with ruff.
#
# Required Technologies:
#   - pytest
#   - FastAPI TestClient
#
# Expected Interfaces:
#   - pytest test functions only.
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - No live LLM calls in CI (mock mode).
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""WBS 1.2.1: Projects CRUD, archive/restore, delete, envelope shape and OpenAPI listing."""

import pytest

from app.schemas.common import ApiSuccess, Project

NEW_PROJECT = {
    "name": "Hajj season ER demand",
    "organization": "Makkah Health Cluster",
    "industry": "Healthcare",
    "initialProblem": "Emergency rooms are overcrowded during Hajj.",
    "desiredOutcome": "Forecast daily ER visits per hospital two weeks ahead.",
}


def create(client, **overrides) -> dict:
    response = client.post("/api/projects", json={**NEW_PROJECT, **overrides})
    assert response.status_code == 201, response.text
    return response.json()["data"]


# ── Envelope ─────────────────────────────────────────────────────────────────


def test_create_returns_contract_envelope(client):
    response = client.post("/api/projects", json=NEW_PROJECT, headers={"X-Request-ID": "req_test1"})
    assert response.status_code == 201
    body = response.json()

    assert set(body) == {"ok", "data", "origin", "requestId"}
    assert body["ok"] is True
    assert body["origin"] == "user"
    assert body["requestId"] == "req_test1"
    # Same validation the shared-fixture test uses, so it matches contracts/project.ts.
    ApiSuccess[Project].model_validate(body)

    project = body["data"]
    assert project["id"].startswith("prj_")
    assert project["status"] == "interviewing"
    assert project["currentStage"] == "interview"
    assert project["stages"]["interview"] == "in_progress"
    assert set(project["stages"]) == {
        "interview",
        "problem",
        "data",
        "quality",
        "cleaning",
        "integration",
        "feasibility",
        "report",
    }
    assert {v for k, v in project["stages"].items() if k != "interview"} == {"not_started"}
    assert project["createdAt"].endswith("Z")
    # Optional fields are omitted, never null (TS: notes?: string, demo?: 'A' | 'C').
    assert "notes" not in project
    assert "demo" not in project


def test_notes_are_kept(client):
    assert create(client, notes="Demo A")["notes"] == "Demo A"


# ── Read ─────────────────────────────────────────────────────────────────────


def test_get_returns_the_project(client):
    created = create(client)
    response = client.get(f"/api/projects/{created['id']}")
    assert response.status_code == 200
    assert response.json()["data"] == created


def test_list_is_newest_first(client):
    first = create(client, name="First")
    second = create(client, name="Second")
    client.patch(f"/api/projects/{first['id']}", json={"notes": "touched"})

    ids = [p["id"] for p in client.get("/api/projects").json()["data"]]
    assert ids == [first["id"], second["id"]]


def test_list_empty(client):
    body = client.get("/api/projects").json()
    assert body["ok"] is True and body["data"] == []


# ── Update ───────────────────────────────────────────────────────────────────


def test_rename_updates_only_that_field(client):
    created = create(client)
    response = client.patch(f"/api/projects/{created['id']}", json={"name": "  Renamed  "})
    assert response.status_code == 200
    updated = response.json()["data"]
    assert updated["name"] == "Renamed"
    assert updated["organization"] == created["organization"]
    assert updated["updatedAt"] >= created["updatedAt"]
    assert updated["createdAt"] == created["createdAt"]


def test_stage_patch_merges_and_persists(client):
    created = create(client)
    pid = created["id"]
    client.patch(f"/api/projects/{pid}", json={"stages": {"interview": "done", "problem": "in_progress"}})
    client.patch(f"/api/projects/{pid}", json={"currentStage": "problem", "stages": {"data": "skipped"}})

    stages = client.get(f"/api/projects/{pid}").json()["data"]
    assert stages["currentStage"] == "problem"
    assert stages["stages"]["interview"] == "done"
    assert stages["stages"]["problem"] == "in_progress"
    assert stages["stages"]["data"] == "skipped"
    assert stages["stages"]["report"] == "not_started"


def test_notes_can_be_cleared(client):
    created = create(client, notes="temp")
    updated = client.patch(f"/api/projects/{created['id']}", json={"notes": None}).json()["data"]
    assert "notes" not in updated


# ── Archive / restore ────────────────────────────────────────────────────────


def test_archive_hides_from_default_list_and_restore_brings_back_status(client):
    keep = create(client, name="Keep")
    old = create(client, name="Old")
    client.patch(f"/api/projects/{old['id']}", json={"status": "feasibility"})

    archived = client.post(f"/api/projects/{old['id']}/archive")
    assert archived.status_code == 200
    assert archived.json()["data"]["status"] == "archived"

    visible = [p["id"] for p in client.get("/api/projects").json()["data"]]
    assert visible == [keep["id"]]
    everything = [p["id"] for p in client.get("/api/projects?includeArchived=true").json()["data"]]
    assert set(everything) == {keep["id"], old["id"]}

    # Archiving twice must not lose the status to restore.
    client.post(f"/api/projects/{old['id']}/archive")
    restored = client.post(f"/api/projects/{old['id']}/restore").json()["data"]
    assert restored["status"] == "feasibility"


def test_archive_via_patch_status(client):
    created = create(client)
    client.patch(f"/api/projects/{created['id']}", json={"status": "archived"})
    assert client.get("/api/projects").json()["data"] == []
    restored = client.post(f"/api/projects/{created['id']}/restore").json()["data"]
    assert restored["status"] == "interviewing"


def test_restore_of_active_project_is_a_no_op(client):
    created = create(client)
    restored = client.post(f"/api/projects/{created['id']}/restore").json()["data"]
    assert restored == created


# ── Delete ───────────────────────────────────────────────────────────────────


def test_delete_removes_and_returns_the_project(client):
    created = create(client)
    response = client.delete(f"/api/projects/{created['id']}")
    assert response.status_code == 200
    assert response.json()["data"]["id"] == created["id"]

    assert client.get(f"/api/projects/{created['id']}").status_code == 404
    assert client.get("/api/projects?includeArchived=true").json()["data"] == []


# ── Errors ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/api/projects/prj_missing"),
        ("patch", "/api/projects/prj_missing"),
        ("delete", "/api/projects/prj_missing"),
        ("post", "/api/projects/prj_missing/archive"),
        ("post", "/api/projects/prj_missing/restore"),
    ],
)
def test_unknown_project_is_not_found(client, method, path):
    kwargs = {"json": {"name": "x"}} if method == "patch" else {}
    response = getattr(client, method)(path, headers={"X-Request-ID": "req_nf"}, **kwargs)
    assert response.status_code == 404
    assert response.json() == {
        "ok": False,
        "requestId": "req_nf",
        "error": {
            "code": "NOT_FOUND",
            "message": "Project not found.",
            "details": {"resource": "Project", "id": "prj_missing"},
        },
    }


@pytest.mark.parametrize(
    "payload",
    [
        {k: v for k, v in NEW_PROJECT.items() if k != "name"},  # missing field
        {**NEW_PROJECT, "name": "   "},  # blank
        {**NEW_PROJECT, "status": "completed"},  # not part of NewProjectInput
    ],
)
def test_invalid_create_is_validation_error(client, payload):
    response = client.post("/api/projects", json=payload)
    assert response.status_code == 422
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == "VALIDATION"
    assert body["error"]["details"]["fields"]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"status": "nope"},
        {"stages": {"nope": "done"}},
        {"stages": {"interview": "nope"}},
        {"name": None},
        {"status": None},
        {"id": "prj_other"},
    ],
)
def test_invalid_patch_is_validation_error(client, payload):
    created = create(client)
    response = client.patch(f"/api/projects/{created['id']}", json=payload)
    assert response.status_code == 422, response.text
    assert response.json()["error"]["code"] == "VALIDATION"
    assert client.get(f"/api/projects/{created['id']}").json()["data"] == created


# ── OpenAPI ──────────────────────────────────────────────────────────────────


def test_openapi_lists_all_project_endpoints(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths["/api/projects"]) == {"get", "post"}
    assert set(paths["/api/projects/{project_id}"]) == {"get", "patch", "delete"}
    assert set(paths["/api/projects/{project_id}/archive"]) == {"post"}
    assert set(paths["/api/projects/{project_id}/restore"]) == {"post"}


# ── Persistence ──────────────────────────────────────────────────────────────


def test_projects_survive_an_app_restart(monkeypatch, tmp_path):
    """Same database, new app process: the data is still there (Compose uses a named volume)."""
    from fastapi.testclient import TestClient

    from app.core.config import get_settings
    from app.core.db import get_engine
    from app.main import create_app

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'restart.db').as_posix()}")
    get_settings.cache_clear()
    get_engine.cache_clear()

    with TestClient(create_app()) as first:
        pid = create(first)["id"]
    get_engine().dispose()
    get_engine.cache_clear()

    with TestClient(create_app()) as second:
        assert second.get(f"/api/projects/{pid}").json()["data"]["id"] == pid
    get_engine().dispose()
