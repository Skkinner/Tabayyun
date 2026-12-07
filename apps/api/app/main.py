# TALI'A (طليعة) — implementation brief (kept for reference).
# Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/main.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 1.2.1 API core:
#   config, PostgreSQL, projects API (P0, 3.5 h); 5.1.1 Merge feature branches into develop (P0, 2.5
#   h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Sun 6 Dec 2026 (Days 1–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: In progress — core and all three module routers mounted (5.1.1)
#
# Purpose: FastAPI application factory: mounts the core routers (projects, files, events,
#   approvals) and the three module routers (discovery, data, wmw), CORS, error handlers, request
#   ids and /health.
#
# Responsibilities:
#   - Create the FastAPI app with title "Tali'a API" and OpenAPI enabled.
#   - Register core routers from app/routers and module routers from
#     app/modules/{discovery,data,wmw}/router.py (module routers registered on Day 6, 5.1.1; until
#     then each owner registers locally in their branch only).
#   - Install error handlers from core/errors.py that return the ApiError envelope.
#   - Startup: create_all tables (core/db.py); no auth middleware by design.
#   - GET /health returning ok + mode (LLM_MODE, LLM_PROVIDER).
#
# Implementation Steps:
#   1. Create the app factory function.
#   2. Add CORS for the web origin from settings.
#   3. Add a request-id middleware (requestId echoed in every envelope).
#   4. Include core routers under /api.
#   5. Include module routers under /api (after merge).
#   6. Add the startup hook that calls db.create_all().
#   7. Smoke test: TestClient GET /health and OpenAPI lists endpoints.
#
# Required Technologies:
#   - Python 3.12 (uv)
#   - FastAPI
#   - Pydantic v2
#   - uvicorn
#
# Expected Interfaces:
#   - create_app() -> FastAPI
#   - module-level app for uvicorn "app.main:app"
#   - GET /health
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#   - [WBS 5.1.1 depends on] All module P0
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - A module router failing to import must not take down the whole API in development — log and
#     continue (decide with team).
#   - No /login, /register or auth routes may ever be added.
#
# Acceptance Criteria:
#   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
#     CI runs lint/type-check/tests for both; pushed by 11:00.
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#   - [WBS 5.1.1] All merged by 13:00; CI green; no edits inside other members’ folders.
#   - OpenAPI lists all project, files, events, approvals and module endpoints after Day 6.
#
# Testing Instructions:
#   - [WBS 1.1.2] Clean-clone check by another member.
#   - [WBS 1.2.1] pytest for CRUD and errors.
#   - [WBS 5.1.1] Build + both test suites after each merge.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.

"""FastAPI application factory: CORS, request ids, ApiError handlers, database startup, /health,
the core routers (projects, files, events, approvals) and the module routers (data, discovery,
Watch Me Work).
There is no auth middleware by design.
"""

import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session

from app.core import db
from app.core.config import get_settings
from app.core.errors import REQUEST_ID_HEADER, register_error_handlers, unhandled_error
from app.modules.data.router import router as data_router
from app.modules.discovery.router import router as discovery_router
from app.modules.wmw import stubs as wmw_store
from app.modules.wmw.router import router as wmw_router
from app.modules.wmw.services.workflows import seed_demo
from app.routers import approvals, events, files, projects


class Health(BaseModel):
    ok: Literal[True] = True
    environment: str
    llmMode: str  # noqa: N815 — camelCase on the wire like every contract
    llmProvider: str  # noqa: N815


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    db.create_all()
    # Watch Me Work keeps its own database (WMW_DB_URL); Demo B and the samples are added when empty.
    wmw_store.create_all()
    with Session(wmw_store.engine) as session:
        seed_demo(session)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Tali'a API", version="0.1.0", lifespan=lifespan)
    register_error_handlers(app)

    @app.middleware("http")
    async def request_id(request: Request, call_next) -> Response:
        """Every request gets an id (reused from the client if sent); envelopes echo it.

        Crashes are turned into the UNKNOWN envelope here, inside CORS, so the browser can read
        them (Starlette's outermost error middleware would answer without CORS headers).
        """
        rid = request.headers.get(REQUEST_ID_HEADER) or f"req_{uuid.uuid4().hex[:12]}"
        request.state.request_id = rid
        try:
            response = await call_next(request)
        except Exception as exc:  # noqa: BLE001 — every crash becomes an ApiError
            response = await unhandled_error(request, exc)
        response.headers[REQUEST_ID_HEADER] = rid
        return response

    # Added last so it wraps everything above, error responses included.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=[REQUEST_ID_HEADER],
    )

    @app.get("/health", response_model=Health, tags=["platform"])
    def health() -> Health:
        return Health(
            environment=settings.environment,
            llmMode=settings.llm_mode,
            llmProvider=settings.llm_provider,
        )

    app.include_router(projects.router)
    app.include_router(files.router)
    app.include_router(events.router)
    app.include_router(approvals.router)
    app.include_router(data_router, prefix="/api")  # its paths leave the /api prefix to the app
    app.include_router(discovery_router)
    app.include_router(wmw_router)
    return app


app = create_app()
