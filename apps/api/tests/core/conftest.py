# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/tests/core/conftest.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: In progress — Day-1 fixtures; SQLite session added with 1.2.1
#
# Purpose: Core backend test placeholder: Shared pytest fixtures: SQLite in-memory session,
#   TestClient, LLM_MODE=mock, temp storage dir.
#
# Responsibilities:
#   - Shared pytest fixtures: SQLite in-memory session, TestClient, LLM_MODE=mock, temp storage
#     dir.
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

"""Shared pytest fixtures for core tests. Day 1: mock LLM mode, temp storage, TestClient and the
Contracts v1 fixture. 1.2.1 adds the SQLite in-memory session."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

CONTRACTS_FIXTURE = (
    Path(__file__).resolve().parents[3] / "web" / "src" / "contracts" / "fixtures" / "contracts-v1.json"
)


@pytest.fixture(autouse=True)
def _test_env(monkeypatch, tmp_path):
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("LLM_MODE", "mock")
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path / "storage"))
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    from app.core.config import get_settings

    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def client() -> TestClient:
    from app.main import create_app

    return TestClient(create_app())


@pytest.fixture(scope="session")
def contracts_fixture() -> dict:
    return json.loads(CONTRACTS_FIXTURE.read_text(encoding="utf-8"))
