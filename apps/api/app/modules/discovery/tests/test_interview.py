# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/tests/test_interview.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.3.1 Interview agent (LangGraph + Claude) (P0, 5.5 h); 5.2.2 Discovery tests and
#   AI evaluation (P0, 2 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Sun 6 Dec 2026 (Days 1–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Discovery test placeholder: Recorded responses: clarification on vague answers,
#   Arabic-only interview, Demo A ≤ 8 turns.
#
# Responsibilities:
#   - Recorded responses: clarification on vague answers, Arabic-only interview, Demo A ≤ 8 turns.
#
# Implementation Steps:
#   1. Write pytest tests with recorded LLM responses (no live calls in CI).
#   2. Use fixtures from ../fixtures.
#
# Required Technologies:
#   - pytest
#
# Expected Interfaces:
#   - pytest functions only.
#
# Dependencies:
#   - [WBS 2.3.1 depends on] 1.2.2 (MOCK mode until then)
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Flaky LLM output is avoided by recorded responses.
#
# Acceptance Criteria:
#   - [WBS 2.3.1] Demo A conversation reaches the target need in ≤ 8 turns; every extracted field
#     quotes or paraphrases the user; works in Arabic.
#   - [WBS 5.2.2] Rubric average recorded; all tests pass in CI.
#
# Testing Instructions:
#   - [WBS 2.3.1] pytest with recorded responses; 5 role-play scripts (eval 5.2.2).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
