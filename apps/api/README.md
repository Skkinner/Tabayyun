# apps/api — FastAPI backend

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 5.5.2 Root documentation (P0, 1 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at own time, no meetings)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Backend overview: one app, core routers + three module routers, MOCK mode, how to run tests.

## Responsibilities

- Layout: app/main.py, app/core (config, db, errors, llm, prompts, storage, events, approvals), app/routers, app/schemas/common.py, app/modules/{discovery,data,wmw}, bench/, data/, tests/core.
- Module rule: each module has router.py, schemas.py, services/, agents/, prompts/, tests/, public.py; cross-module calls only through public.py.
- Long tasks run as FastAPI background tasks and report progress via events.emit().
- Run: uv sync; uv run uvicorn app.main:app --reload; uv run pytest; uv run ruff check.

## Implementation Steps

1. Keep this README current as core releases land (0.1, 0.2, 0.3).

## Required Technologies

- FastAPI
- uv
- pytest
- ruff

## Expected Interfaces

- —

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- LLM_MODE=mock by default.

## Acceptance Criteria

- [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api; CI runs lint/type-check/tests for both; pushed by 11:00.
- [WBS 5.5.2] A new developer runs everything from README alone.

## Testing Instructions

- [WBS 1.1.2] Clean-clone check by another member.
- [WBS 5.5.2] Peer read-through.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
