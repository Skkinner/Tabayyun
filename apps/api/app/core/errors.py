# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/errors.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.1 API core: config, PostgreSQL, projects API (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Error model and handlers mapping exceptions to the ApiError envelope with ErrorCode;
#   LLM failures return UNKNOWN with a retry hint, never a raw stack trace.
#
# Responsibilities:
#   - Define an application exception carrying ErrorCode (VALIDATION, UNSUPPORTED_FILE,
#     FILE_TOO_LARGE, UPLOAD_FAILED, NOT_FOUND, INSUFFICIENT_DATA, MISSING_TARGET, SANDBOX_FAILED,
#     UNKNOWN) and optional details.
#   - Handlers for app exceptions, RequestValidationError (→ VALIDATION) and unhandled errors (→
#     UNKNOWN).
#   - Always include requestId.
#
# Implementation Steps:
#   1. Define the exception type.
#   2. Write the three handlers.
#   3. Register them in main.py.
#   4. pytest each mapping.
#
# Required Technologies:
#   - FastAPI exception handlers
#
# Expected Interfaces:
#   - AppError(code, message, details=None)
#   - register_error_handlers(app)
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
#   - Never echo file contents or PII in error messages.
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
