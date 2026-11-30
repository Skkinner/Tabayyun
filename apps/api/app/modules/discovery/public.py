# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/public.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 5.2.3 Discovery integration fixes (P0, 1 h)
# Priority: P0
# Scheduled Date: Mon 7 Dec 2026 (Day 7)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Public API of the discovery module for other modules (read-only imports). Exposed at
#   the P0 freeze (D5 21:00).
#
# Responsibilities:
#   - get_problem(project_id) → approved ProblemStatement (consumed by Data, M3, at integration).
#   - get_module_summary() → ModuleSummary for the dashboard.
#
# Implementation Steps:
#   1. Define the functions with stable signatures early (D1) returning fixtures.
#   2. Back them with real services before the freeze.
#   3. Never expose internals.
#
# Required Technologies:
#   - Python
#
# Expected Interfaces:
#   - get_problem(project_id: str) -> ProblemStatement | None
#   - get_module_summary() -> ModuleSummary
#
# Dependencies:
#   - [WBS 5.2.3 depends on] 5.1.1
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - No approved problem yet → None (callers handle it).
#
# Acceptance Criteria:
#   - [WBS 5.2.3] All P0 bugs assigned to M2 closed.
#
# Testing Instructions:
#   - [WBS 5.2.3] Re-run tests.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
