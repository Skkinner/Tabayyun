# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/schemas/common.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec 2026 (Day 1)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Shared Pydantic models mirroring contracts/common.ts, project.ts and agents.ts:
#   ApiSuccess[T], ApiErrorBody, ApiError, DataOrigin, ErrorCode, Project, NewProjectInput,
#   AgentEvent, HumanApprovalRequest, ModuleSummary.
#
# Responsibilities:
#   - DataOrigin = Literal["simulated","computed","user","ai"] ("ai" = live Claude output).
#   - Generic ApiSuccess[T] { ok: True, data, origin, requestId }; ApiError { ok: False, error,
#     requestId }.
#   - camelCase on the wire via model_config alias_generator so TS and Python match 1:1.
#   - Module models live in modules/<m>/schemas.py (written by module owners from the same TS
#     spec).
#
# Implementation Steps:
#   1. Transcribe section 16 Pydantic mirror.
#   2. Add the alias generator config shared by all models (a base model class).
#   3. Write the shared-fixture serialization test (same JSON validated in TS and Python).
#
# Required Technologies:
#   - Pydantic v2
#
# Expected Interfaces:
#   - ApiSuccess[T], ApiError, ApiErrorBody, CamelModel base, Project, AgentEvent,
#     HumanApprovalRequest, ModuleSummary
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
#   - DataOrigin "ai" now exists in both TS and Pydantic (kickoff decision Q01); the
#     shared-fixture test must cover all four values.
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
