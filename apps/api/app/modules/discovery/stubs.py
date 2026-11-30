# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/stubs.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.1.1 Discovery fixtures and mock services (P0, 2 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec 2026 (Day 1)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Local stubs with the SAME names and signatures as core.llm.complete_structured(),
#   core.events.emit() and core.approvals so discovery code runs before M1 releases them.
#
# Responsibilities:
#   - complete_structured stub returning discovery fixtures labelled simulated.
#   - emit stub logging events.
#   - approvals stub storing requests in memory.
#   - Switching to core is an import change only; delete this file after Day 6.
#
# Implementation Steps:
#   1. Write the three stubs on Day 1.
#   2. Import through one module-level indirection so the swap is one line.
#   3. Remove after integration.
#
# Required Technologies:
#   - Python
#
# Expected Interfaces:
#   - complete_structured(...)
#   - emit(event)
#   - create_request(...) / decide(...)
#
# Dependencies:
#   - [WBS 2.1.1 depends on] Contracts draft
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Stub signatures must track core exactly — compare on each shared release.
#
# Acceptance Criteria:
#   - [WBS 2.1.1] Fixtures type-check; the same JSON feeds frontend mocks and backend MOCK mode.
#
# Testing Instructions:
#   - [WBS 2.1.1] Service unit tests.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
