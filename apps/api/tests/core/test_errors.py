# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_errors.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Implemented — WBS 1.2.1 (Day 2)
#
# Purpose: Core backend test placeholder: ErrorCode mapping, requestId present, no stack traces.
#
# Responsibilities:
#   - ErrorCode mapping, requestId present, no stack traces.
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

"""WBS 1.2.1: every failure becomes the ApiError envelope with a requestId and no stack trace."""

import pytest
from fastapi import APIRouter
from fastapi.testclient import TestClient

from app.core.errors import STATUS_BY_CODE, AppError
from app.schemas.common import ApiError

boom = APIRouter()


@boom.get("/_test/app-error/{code}")
def raise_app_error(code: str):
    raise AppError(code, "Readable message.", {"hint": "x"})  # type: ignore[arg-type]


@boom.get("/_test/crash")
def crash():
    raise RuntimeError("secret internals: /etc/passwd row 42")


@boom.get("/_test/typed/{n}")
def typed(n: int):
    return {"n": n}


@pytest.fixture
def app_client():
    from app.main import create_app

    app = create_app()
    app.include_router(boom)
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def assert_envelope(response, code: str, status: int) -> dict:
    assert response.status_code == status
    body = response.json()
    ApiError.model_validate(body)  # matches contracts/common.ts ApiError
    assert body["ok"] is False
    assert body["error"]["code"] == code
    assert body["requestId"] == response.headers["X-Request-ID"]
    assert body["requestId"].startswith("req_")
    return body


@pytest.mark.parametrize("code", sorted(STATUS_BY_CODE))
def test_every_error_code_maps_to_its_status(app_client, code):
    body = assert_envelope(app_client.get(f"/_test/app-error/{code}"), code, STATUS_BY_CODE[code])
    assert body["error"]["message"] == "Readable message."
    assert body["error"]["details"] == {"hint": "x"}


def test_request_validation_is_validation_without_echoing_input(app_client):
    body = assert_envelope(app_client.get("/_test/typed/not-a-number"), "VALIDATION", 422)
    assert body["error"]["details"]["fields"][0]["loc"] == ["path", "n"]
    assert "not-a-number" not in str(body)


def test_unknown_route_is_not_found(app_client):
    body = assert_envelope(app_client.get("/api/nothing-here"), "NOT_FOUND", 404)
    assert "details" not in body["error"]


def test_wrong_method_is_validation(app_client):
    assert_envelope(app_client.put("/health"), "VALIDATION", 405)


def test_crash_is_unknown_with_retry_hint_and_no_stack_trace(app_client):
    response = app_client.get("/_test/crash", headers={"X-Request-ID": "req_crash"})
    body = assert_envelope(response, "UNKNOWN", 500)
    assert body["requestId"] == "req_crash"
    assert body["error"]["details"] == {"retryable": True}
    assert "secret" not in response.text
    assert "Traceback" not in response.text


def test_crash_response_keeps_cors_headers(app_client):
    response = app_client.get("/_test/crash", headers={"Origin": "http://localhost:3000"})
    assert response.status_code == 500
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
