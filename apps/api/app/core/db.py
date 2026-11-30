# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/db.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h); 1.2.4 Agent event
#   bus, SSE stream, approvals API (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Thu 3 Dec 2026 (Days 2–3)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: SQLModel engine/session for PostgreSQL 16 and the core tables: projects, files,
#   agent_events, approval_requests, llm_calls (token + cost log).
#
# Responsibilities:
#   - Engine from DATABASE_URL; session dependency for routers.
#   - create_all on start (no migration tool in this sprint).
#   - Core tables: Project (mirrors contracts/project.ts), StoredFile (random storage name,
#     project id, kind, size, owner module), AgentEventRow, ApprovalRequestRow, LlmCall (route,
#     model, input/output tokens, estimated cost at $4 / $20 per million tokens, prompt version).
#   - Module tables are defined inside each module (e.g. modules/data) and registered with the
#     same metadata.
#   - Named Docker volume so data survives container restarts.
#
# Implementation Steps:
#   1. Create engine + get_session dependency.
#   2. Define the core SQLModel tables.
#   3. Expose create_all().
#   4. pytest with SQLite in-memory for CRUD.
#
# Required Technologies:
#   - SQLModel
#   - PostgreSQL 16
#   - SQLite (tests only)
#
# Expected Interfaces:
#   - engine
#   - get_session() dependency
#   - create_all()
#   - core table models
#
# Dependencies:
#   - [WBS 1.2.1 depends on] 1.1.3
#   - [WBS 1.2.4 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Delete project cascades to files, events, approvals and module rows.
#   - JSON columns for nested contract fields (stages, schema).
#
# Acceptance Criteria:
#   - [WBS 1.2.1] OpenAPI lists all project endpoints; envelope matches contract; data survives
#     container restarts (named volume).
#   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
#     module via callback.
#
# Testing Instructions:
#   - [WBS 1.2.1] pytest for CRUD and errors.
#   - [WBS 1.2.4] pytest with TestClient streaming.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.
