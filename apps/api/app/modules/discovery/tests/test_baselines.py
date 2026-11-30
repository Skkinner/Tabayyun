# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/tests/test_baselines.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon (P0, 5 h); 5.2.2 Discovery
#   tests and AI evaluation (P0, 2 h)
# Priority: P0
# Scheduled Date: Fri 4 Dec – Sun 6 Dec 2026 (Days 4–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Discovery test placeholder: Time split, fixed seed, measured MAE/MAPE vs naive.
#
# Responsibilities:
#   - Time split, fixed seed, measured MAE/MAPE vs naive.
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
#   - [WBS 2.5.2 depends on] Cleaned dataset (fixture CSV until integration)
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
#   - [WBS 2.5.2] No leakage (split by time); results reproducible with fixed seed; numbers shown
#     are measured, not illustrative.
#   - [WBS 5.2.2] Rubric average recorded; all tests pass in CI.
#
# Testing Instructions:
#   - [WBS 2.5.2] pytest on fixture CSV.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
