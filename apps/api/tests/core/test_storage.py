# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_storage.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.3 File storage and upload endpoint (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Implemented — WBS 1.2.3 (Thu 3 Dec, ahead of the Day 5 slot; see Q04)
#
# Purpose: Core backend test placeholder: Type/size validation, random names, never publicly
#   served, delete cascade.
#
# Responsibilities:
#   - Type/size validation, random names, never publicly served, delete cascade.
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
#   - [WBS 1.2.3 depends on] 1.2.1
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
#   - [WBS 1.2.3] Rejects wrong type/size with ErrorCode; files never served publicly; delete
#     cascades.
#
# Testing Instructions:
#   - [WBS 1.2.3] pytest for validation and delete.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""WBS 1.2.3: type/size validation, random names, never publicly served, delete cascade."""

import io
from pathlib import Path

import pytest
from sqlmodel import Session, select

from app.core import storage
from app.core.db import ProjectRow, StoredFile, get_engine
from app.core.errors import AppError, NotFoundError
from app.schemas.common import ApiSuccess

NEW_PROJECT = {
    "name": "Hajj season ER demand",
    "organization": "Makkah Health Cluster",
    "industry": "Healthcare",
    "initialProblem": "Emergency rooms are overcrowded during Hajj.",
    "desiredOutcome": "Forecast daily ER visits per hospital two weeks ahead.",
}
CSV = b"hospital,date,visits\nKing Abdullah,2024-06-14,312\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
PDF = b"%PDF-1.7\n" + b"x" * 32


def make_project(client) -> str:
    response = client.post("/api/projects", json=NEW_PROJECT)
    assert response.status_code == 201
    return response.json()["data"]["id"]


def upload(client, *, name="visits.csv", content=CSV, mime="text/csv", **form):
    form.setdefault("module", "data")
    return client.post("/api/files", data=form, files={"file": (name, content, mime)})


def storage_dir() -> Path:
    return storage.storage_root()


def disk_files() -> list[Path]:
    root = storage_dir()
    return [p for p in root.rglob("*") if p.is_file()] if root.exists() else []


def rows() -> list[StoredFile]:
    with Session(get_engine()) as session:
        return list(session.exec(select(StoredFile)).all())


def assert_error(response, status: int, code: str) -> dict:
    assert response.status_code == status, response.text
    body = response.json()
    assert body["ok"] is False
    assert body["error"]["code"] == code
    assert body["requestId"]
    return body["error"]


# ── Upload ───────────────────────────────────────────────────────────────────


def test_upload_returns_metadata_and_stores_under_a_random_name(client):
    pid = make_project(client)
    response = upload(client, projectId=pid, name="visits 2024.csv")

    assert response.status_code == 201, response.text
    body = response.json()
    ApiSuccess[dict].model_validate(body)
    data = body["data"]
    assert set(data) == {"id", "name", "kind", "sizeBytes"}
    assert data["id"].startswith("fil_")
    assert data == {"id": data["id"], "name": "visits 2024.csv", "kind": "csv", "sizeBytes": len(CSV)}

    [stored] = disk_files()
    assert stored.read_bytes() == CSV
    assert stored.parent == storage_dir() / "projects" / pid
    assert "visits" not in stored.name and stored.suffix == ".csv"

    [row] = rows()
    assert row.owner_module == "data" and row.project_id == pid and row.mime_type == "text/csv"
    assert len(row.sha256) == 64


@pytest.mark.parametrize(
    ("module", "name", "content", "mime", "kind"),
    [
        ("data", "visits.xlsx", b"PK\x03\x04rest", "application/octet-stream", "xlsx"),
        ("data", "report.PDF", PDF, "application/pdf", "pdf"),
        ("wmw", "shot-01.png", PNG, "image/png", "png"),
        ("wmw", "shot.jpg", b"\xff\xd8\xff\xe0rest", "image/jpeg", "jpeg"),
        ("wmw", "shot.webp", b"RIFF\x00\x00\x00\x00WEBPVP8 ", "image/webp", "webp"),
        ("wmw", "routine.mp4", b"\x00\x00\x00\x20ftypisom", "video/mp4", "mp4"),
        ("wmw", "routine.webm", b"\x1a\x45\xdf\xa3rest", "video/webm", "webm"),
        ("discovery", "notes.md", "# ملاحظات\n".encode(), "text/markdown", "md"),
        ("data", "excel-export.csv", CSV, "application/vnd.ms-excel", "csv"),  # Windows MIME
    ],
)
def test_accepted_kinds_per_module(client, module, name, content, mime, kind):
    pid = make_project(client)
    response = upload(client, projectId=pid, module=module, name=name, content=content, mime=mime)
    assert response.status_code == 201, response.text
    assert response.json()["data"]["kind"] == kind


def test_path_traversal_in_the_name_never_reaches_the_disk(client):
    pid = make_project(client)
    response = upload(client, projectId=pid, name="../../../etc/evil.csv")
    assert response.status_code == 201
    assert response.json()["data"]["name"] == "evil.csv"
    [stored] = disk_files()
    assert stored.parent == storage_dir() / "projects" / pid


def test_workflow_scope_uses_its_own_folder(client):
    response = upload(client, workflowId="wf_123", module="wmw", name="a.png", content=PNG, mime="image/png")
    assert response.status_code == 201, response.text
    [stored] = disk_files()
    assert stored.parent == storage_dir() / "workflows" / "wf_123"


# ── Validation ───────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("module", "name", "content", "mime"),
    [
        ("data", "tool.exe", b"MZ\x90\x00", "application/octet-stream"),  # unknown extension
        ("data", "noextension", CSV, "text/csv"),
        ("data", "shot.png", PNG, "image/png"),  # a kind the data module does not take
        ("data", "visits.csv", CSV, "image/png"),  # MIME does not match the extension
        ("wmw", "shot.png", PNG, "application/octet-stream"),  # images must declare image/*
        ("data", "report.pdf", b"not really a pdf", "application/pdf"),  # content signature
        ("data", "renamed.xlsx", CSV, "application/octet-stream"),
        ("data", "binary.csv", b"a,b\n\x00\x01\x02", "text/csv"),  # NUL bytes in a text kind
    ],
)
def test_wrong_type_is_unsupported_file(client, module, name, content, mime):
    pid = make_project(client)
    response = upload(client, projectId=pid, module=module, name=name, content=content, mime=mime)
    error = assert_error(response, 415, "UNSUPPORTED_FILE")
    assert "not really" not in str(error)  # contents are never echoed
    assert disk_files() == [] and rows() == []


def test_too_large_is_rejected_and_leaves_nothing_behind(client, monkeypatch):
    monkeypatch.setitem(storage.MODULE_LIMITS_MB["data"], "csv", 1)
    pid = make_project(client)

    ok = upload(client, projectId=pid, content=b"a" * storage.MB)  # exactly the limit
    assert ok.status_code == 201

    response = upload(client, projectId=pid, content=b"a" * (storage.MB + 1))
    error = assert_error(response, 413, "FILE_TOO_LARGE")
    assert error["details"] == {"kind": "csv", "maxBytes": storage.MB}
    assert len(disk_files()) == 1 and len(rows()) == 1  # only the first upload, no .part file


def test_global_ceiling_caps_module_limits(client, monkeypatch):
    monkeypatch.setenv("MAX_UPLOAD_MB", "1")
    from app.core.config import get_settings

    get_settings.cache_clear()
    pid = make_project(client)
    response = upload(client, projectId=pid, content=b"a" * (storage.MB + 1))
    assert_error(response, 413, "FILE_TOO_LARGE")


def test_empty_file_is_validation_error(client):
    pid = make_project(client)
    assert_error(upload(client, projectId=pid, content=b""), 422, "VALIDATION")
    assert disk_files() == [] and rows() == []


@pytest.mark.parametrize(
    "form",
    [
        {},  # no scope
        {"projectId": "prj_a", "workflowId": "wf_b"},  # both
        {"workflowId": "../escape"},  # unsafe id
        {"workflowId": "wf_1", "module": "billing"},  # unknown module
    ],
)
def test_bad_scope_or_module_is_validation_error(client, form):
    assert_error(upload(client, **form), 422, "VALIDATION")
    assert disk_files() == []


def test_missing_file_part_is_validation_error(client):
    pid = make_project(client)
    response = client.post("/api/files", data={"module": "data", "projectId": pid})
    assert_error(response, 422, "VALIDATION")


def test_unknown_project_is_not_found(client):
    assert_error(upload(client, projectId="prj_missing"), 404, "NOT_FOUND")
    assert disk_files() == []


def test_disk_failure_is_upload_failed(client, monkeypatch, tmp_path):
    blocker = tmp_path / "not-a-dir"
    blocker.write_text("x")
    monkeypatch.setenv("STORAGE_DIR", str(blocker))
    from app.core.config import get_settings

    get_settings.cache_clear()
    pid = make_project(client)
    assert_error(upload(client, projectId=pid), 400, "UPLOAD_FAILED")
    assert rows() == []


# ── Never served publicly ────────────────────────────────────────────────────


def test_no_route_serves_file_bytes(client):
    pid = make_project(client)
    file_id = upload(client, projectId=pid).json()["data"]["id"]
    [stored] = disk_files()
    rel = stored.relative_to(storage_dir()).as_posix()

    paths = client.get("/openapi.json").json()["paths"]
    assert set(paths["/api/files"]) == {"post"}
    assert set(paths["/api/files/{file_id}"]) == {"get"}
    assert not [p for p in paths if p.startswith("/api/files") and p.count("/") > 3]

    for url in (f"/storage/{rel}", f"/{rel}", f"/api/files/{file_id}/content", f"/api/files/{rel}"):
        response = client.get(url)
        assert response.status_code in (404, 405, 422), url
        assert CSV not in response.content


def test_metadata_is_for_the_owner_module_only(client):
    pid = make_project(client)
    file_id = upload(client, projectId=pid).json()["data"]["id"]

    owner = client.get(f"/api/files/{file_id}", params={"module": "data"})
    assert owner.status_code == 200
    info = owner.json()["data"]
    assert info["ownerModule"] == "data" and info["projectId"] == pid and info["kind"] == "csv"
    assert "storageName" not in info and "sha256" not in info

    assert_error(client.get(f"/api/files/{file_id}", params={"module": "wmw"}), 404, "NOT_FOUND")
    assert_error(client.get(f"/api/files/{file_id}"), 422, "VALIDATION")  # module is required


def test_open_for_module_reads_server_side(client):
    pid = make_project(client)
    file_id = upload(client, projectId=pid).json()["data"]["id"]
    with Session(get_engine()) as session:
        assert storage.open_for_module(session, file_id, "data").read_bytes() == CSV
        with pytest.raises(NotFoundError):
            storage.open_for_module(session, file_id, "discovery")
        with pytest.raises(NotFoundError):
            storage.open_for_module(session, "fil_missing", "data")


def test_save_stream_for_module_code(client):
    pid = make_project(client)
    with Session(get_engine()) as session:
        row = storage.save_stream(
            session,
            io.BytesIO(PDF),
            filename="scan.pdf",
            content_type="application/pdf",
            owner_module="data",
            project_id=pid,
        )
        assert row.kind == "pdf" and row.size_bytes == len(PDF)
        with pytest.raises(AppError) as exc:
            storage.save_stream(
                session,
                io.BytesIO(PDF),
                filename="scan.pdf",
                content_type="application/pdf",
                owner_module="data",
            )
        assert exc.value.code == "VALIDATION"


# ── Delete ───────────────────────────────────────────────────────────────────


def test_deleting_a_project_deletes_its_files(client):
    doomed = make_project(client)
    kept = make_project(client)
    upload(client, projectId=doomed)
    upload(client, projectId=doomed, module="wmw", name="a.png", content=PNG, mime="image/png")
    kept_id = upload(client, projectId=kept).json()["data"]["id"]
    assert len(disk_files()) == 3

    assert client.delete(f"/api/projects/{doomed}").status_code == 200

    assert [r.id for r in rows()] == [kept_id]
    assert not (storage_dir() / "projects" / doomed).exists()
    assert [p.parent.name for p in disk_files()] == [kept]


def test_files_rows_cascade_at_the_database_level(client):
    pid = make_project(client)
    upload(client, projectId=pid)
    with Session(get_engine()) as session:
        session.delete(session.get(ProjectRow, pid))
        session.commit()
    assert rows() == []


def test_delete_one_file(client):
    pid = make_project(client)
    first = upload(client, projectId=pid).json()["data"]["id"]
    second = upload(client, projectId=pid).json()["data"]["id"]
    with Session(get_engine()) as session:
        path = storage.open_for_module(session, first, "data")
        storage.delete(session, first)
        assert not path.exists()
        with pytest.raises(NotFoundError):
            storage.delete(session, first)
    assert [r.id for r in rows()] == [second]
    assert len(disk_files()) == 1


def test_delete_for_workflow(client):
    for name in ("a.png", "b.png"):
        upload(client, workflowId="wf_9", module="wmw", name=name, content=PNG, mime="image/png")
    other = upload(client, workflowId="wf_10", module="wmw", name="c.png", content=PNG, mime="image/png")
    with Session(get_engine()) as session:
        assert storage.delete_for_workflow(session, "wf_9") == 2
    assert [r.id for r in rows()] == [other.json()["data"]["id"]]
    assert not (storage_dir() / "workflows" / "wf_9").exists()


def test_deleting_a_project_without_files_is_fine(client):
    pid = make_project(client)
    assert client.delete(f"/api/projects/{pid}").status_code == 200
