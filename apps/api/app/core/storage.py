# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/storage.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.3 File storage and upload endpoint (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Private file storage on a volume: random storage names, per-project folders, metadata
#   rows, server-side reads only, cascade delete.
#
# Responsibilities:
#   - save(upload, project_id | workflow_id, owner_module) → file id + metadata.
#   - Validate type and size against per-module limits; raise UNSUPPORTED_FILE / FILE_TOO_LARGE.
#   - open_for_module(file_id, module) for server-side reads; files are never served publicly.
#   - delete_for_project(project_id) and delete(file_id) with logging (used by WMW to delete
#     recordings).
#
# Implementation Steps:
#   1. Define the function signatures first (stub with a temp folder on D1 for M3/M4).
#   2. Implement random names (uuid) and per-project folders.
#   3. Persist StoredFile rows.
#   4. pytest for validation and delete.
#
# Required Technologies:
#   - FastAPI UploadFile
#   - pathlib
#   - SQLModel
#
# Expected Interfaces:
#   - save(...) -> StoredFile
#   - open_for_module(file_id, module) -> path/stream
#   - delete(file_id)
#   - delete_for_project(project_id)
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
#   - Path traversal in original file names (never used on disk).
#   - Disk full → UPLOAD_FAILED.
#   - Plan schedules this on Day 5 but dependents expect it on Day 3 — see docs/open-questions.md.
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
