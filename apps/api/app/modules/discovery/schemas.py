# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/schemas.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.1.2 Routes, router and schemas skeleton (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec 2026 (Day 1)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Pydantic models for discovery types mirroring contracts/discovery.ts and
#   contracts/feasibility.ts (InterviewMessage, AiTask, ProblemStatementFields, ProblemStatement,
#   ModelEvaluation, FeasibilityResult, DiagnosticReport) plus internal agent I/O models.
#
# Responsibilities:
#   - Public models: exact mirror of the TS spec, camelCase aliases via the shared base model.
#   - Agent output model for each interview turn: { reply, kind, fieldsUpdated, problemPatch,
#     missing[] }.
#   - Report section output model with evidenceRefs.
#
# Implementation Steps:
#   1. Transcribe the TS spec into Pydantic models on Day 1.
#   2. Write a test that loads each shared JSON fixture and validates it.
#   3. Mirror kickoff decision Q02 exactly (model enum incl. xgboost, autogluon, lstm, prophet;
#      illustrative: bool). Any further contract additions go to M1 via a "contracts" PR.
#
# Required Technologies:
#   - Pydantic v2
#
# Expected Interfaces:
#   - Pydantic models listed in Purpose.
#
# Dependencies:
#   - [WBS 2.1.2 depends on] 1.1.2
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Kickoff decision Q02: the model enum includes xgboost, autogluon, lstm and prophet, and
#     illustrative is a boolean (false for every measured result).
#
# Acceptance Criteria:
#   - [WBS 2.1.2] Routes reachable; OpenAPI shows discovery endpoints.
#
# Testing Instructions:
#   - [WBS 2.1.2] Render + API smoke tests.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
