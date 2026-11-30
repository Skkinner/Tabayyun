# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/router.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.1.2 Routes, router and schemas skeleton (P0, 1.5 h); 2.3.1 Interview agent
#   (LangGraph + Claude) (P0, 5.5 h); 2.4.1 Problem statement review, edit, approve (front + back)
#   (P0, 2.5 h); 2.5.1 Feasibility checks (backend) (P0, 3 h); 2.6.1 Report writer agent (backend)
#   (P0, 3 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Sun 6 Dec 2026 (Days 1–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: FastAPI router for discovery endpoints. Day 1 returns fixtures; real services are wired
#   as they land.
#
# Responsibilities:
#   - POST /api/projects/{id}/interview/messages → { reply: InterviewMessage; problem:
#     ProblemStatement }.
#   - GET / PUT /api/projects/{id}/problem and POST /api/projects/{id}/problem/approve →
#     ProblemStatement (versioned).
#   - GET /api/projects/{id}/feasibility → FeasibilityResult with measured ModelEvaluation[].
#   - POST / GET /api/projects/{id}/report?locale=ar|en → DiagnosticReport.
#   - GET /api/discovery/summary → ModuleSummary for the dashboard (path to confirm with M1).
#   - All responses use the ApiResponse envelope; long work runs as background tasks with
#     events.emit().
#
# Implementation Steps:
#   1. Create an APIRouter with prefix /api and tag "discovery".
#   2. Day 1: each route returns the matching fixture with origin "simulated".
#   3. Wire services: interview agent (2.3.1), problem service (2.4.1), feasibility (2.5.1),
#      report agent (2.6.1).
#   4. Register locally for development; M1 mounts it in main.py on Day 6.
#   5. Smoke test that OpenAPI shows all discovery endpoints.
#
# Required Technologies:
#   - Python 3.12
#   - FastAPI
#   - Pydantic v2
#
# Expected Interfaces:
#   - router: APIRouter (imported by app/main.py)
#
# Dependencies:
#   - [WBS 2.1.2 depends on] 1.1.2
#   - [WBS 2.3.1 depends on] 1.2.2 (MOCK mode until then)
#   - [WBS 2.4.1 depends on] 2.3.1
#   - [WBS 2.5.1 depends on] Data summary fixture (real data at integration)
#   - [WBS 2.6.1 depends on] 2.5.1, 2.6.0
#   - schemas.py
#   - services/*
#   - agents/*
#   - core/errors.py (AppError)
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Unknown project id → NOT_FOUND.
#   - Report requested before feasibility → INSUFFICIENT_DATA with a clear message.
#
# Acceptance Criteria:
#   - [WBS 2.1.2] Routes reachable; OpenAPI shows discovery endpoints.
#   - [WBS 2.3.1] Demo A conversation reaches the target need in ≤ 8 turns; every extracted field
#     quotes or paraphrases the user; works in Arabic.
#   - [WBS 2.4.1] Approval required to continue; versions stored in DB.
#   - [WBS 2.5.1] Demo C returns no_go or needs_more_data; missing target returns needs_more_data;
#     every criterion has a note.
#   - [WBS 2.6.1] No number appears that is not in the input JSON (automatic check); both
#     languages generated.
#   - OpenAPI shows discovery endpoints.
#
# Testing Instructions:
#   - [WBS 2.1.2] Render + API smoke tests.
#   - [WBS 2.3.1] pytest with recorded responses; 5 role-play scripts (eval 5.2.2).
#   - [WBS 2.4.1] API + UI tests.
#   - [WBS 2.5.1] pytest per decision path.
#   - [WBS 2.6.1] Grounding check test.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
