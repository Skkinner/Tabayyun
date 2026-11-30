/**
 * TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
 * This file intentionally contains no executable code. It is the implementation
 * brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/project-repository.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h); 1.3.4 Dashboard and projects
 *   page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Sat 5 Dec 2026 (Days 1–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
 *
 * Purpose: ProjectRepository implementations: an in-memory adapter (Day 1, used by M2/M3 in mock
 *   mode) and an API adapter over /api/projects (after 1.2.1).
 *
 * Responsibilities:
 *   - InMemoryProjectRepository seeded with Demo A and Demo C projects (seeds come from fixtures,
 *     not invented here).
 *   - ApiProjectRepository calling GET/POST/PATCH/DELETE /api/projects.
 *   - Factory choosing the adapter from dataSource("platform").
 *
 * Implementation Steps:
 *   1. Implement both adapters behind the ProjectRepository interface.
 *   2. Export getProjectRepository().
 *   3. Unit-test CRUD + archive on the in-memory adapter.
 *
 * Required Technologies:
 *   - TypeScript
 *
 * Expected Interfaces:
 *   - getProjectRepository(): ProjectRepository
 *
 * Dependencies:
 *   - [WBS 1.1.3 depends on] 1.1.2
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Concurrent edits in two tabs (last write wins).
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.3] All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00,
 *     additive changes only after.
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *
 * Testing Instructions:
 *   - [WBS 1.1.3] tsc + pytest import test.
 *   - [WBS 1.3.4] Component + API integration tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */
