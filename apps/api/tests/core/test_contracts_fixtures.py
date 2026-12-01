# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/test_contracts_fixtures.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec 2026 (Day 1)
# Status: Implemented — WBS 1.1.3 (Day 1)
#
# Purpose: Core backend test placeholder: Shared JSON fixtures validate against common Pydantic
#   models (TS/Python parity).
#
# Responsibilities:
#   - Shared JSON fixtures validate against common Pydantic models (TS/Python parity).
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
#   - [WBS 1.1.3 depends on] 1.1.2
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
#   - [WBS 1.1.3] All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00,
#     additive changes only after.
#
# Testing Instructions:
#   - [WBS 1.1.3] tsc + pytest import test.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""Contracts v1 parity: the shared JSON fixture (apps/web/src/contracts/fixtures/contracts-v1.json)
validates against the Pydantic mirror and round-trips to identical camelCase JSON."""

import pytest
from pydantic import ValidationError

from app.schemas.common import (
    AgentEvent,
    ApiError,
    ApiSuccess,
    HumanApprovalRequest,
    ModuleSummary,
    Project,
)


def _roundtrip(model, payload: dict) -> dict:
    return model.model_validate(payload).model_dump(by_alias=True, exclude_none=True)


def test_project_envelope(contracts_fixture):
    payload = contracts_fixture["projectSuccess"]
    parsed = ApiSuccess[Project].model_validate(payload)
    assert parsed.data.initial_problem.startswith("Emergency rooms")
    assert parsed.data.stages["integration"] == "skipped"
    assert _roundtrip(ApiSuccess[Project], payload) == payload


def test_error_envelope(contracts_fixture):
    payload = contracts_fixture["error"]
    assert ApiError.model_validate(payload).error.code == "UNSUPPORTED_FILE"
    assert _roundtrip(ApiError, payload) == payload


def test_agent_event_and_approval(contracts_fixture):
    for model, key in ((AgentEvent, "agentEvent"), (HumanApprovalRequest, "approvalRequest")):
        payload = contracts_fixture[key]
        assert _roundtrip(model, payload) == payload


def test_every_data_origin(contracts_fixture):
    payloads = contracts_fixture["originsSuccess"]
    origins = {ApiSuccess[ModuleSummary].model_validate(p).origin for p in payloads}
    assert origins == {"simulated", "computed", "user", "ai"}


def test_unknown_enum_values_are_rejected(contracts_fixture):
    bad = {**contracts_fixture["agentEvent"], "status": "done"}
    with pytest.raises(ValidationError):
        AgentEvent.model_validate(bad)

    bad_error = {**contracts_fixture["error"], "error": {"code": "TEAPOT", "message": "x"}}
    with pytest.raises(ValidationError):
        ApiError.model_validate(bad_error)
