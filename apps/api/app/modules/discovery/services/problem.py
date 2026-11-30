# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/services/problem.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.4.1 Problem statement review, edit, approve (front + back) (P0, 2.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Problem statement service: get/update with versioning and the approval gate before data
#   work.
#
# Responsibilities:
#   - PUT creates a new version; editing after approval → v2 and later stages set to needs_review
#     (Project.stages).
#   - approve() sets status approved + approvedAt and project status problem_approved.
#   - Versions stored in the database (module table).
#
# Implementation Steps:
#   1. Define the module SQLModel table for problem versions.
#   2. Implement get/update/approve.
#   3. Update project stages through the projects API/core (not by editing core code).
#   4. API + UI tests.
#
# Required Technologies:
#   - SQLModel
#   - Pydantic v2
#
# Expected Interfaces:
#   - get_problem(project_id)
#   - update_problem(project_id, patch) -> ProblemStatement
#   - approve_problem(project_id) -> ProblemStatement
#
# Dependencies:
#   - [WBS 2.4.1 depends on] 2.3.1
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Approve with missing mandatory fields → VALIDATION listing them.
#   - Concurrent edits → version conflict error.
#
# Acceptance Criteria:
#   - [WBS 2.4.1] Approval required to continue; versions stored in DB.
#
# Testing Instructions:
#   - [WBS 2.4.1] API + UI tests.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
