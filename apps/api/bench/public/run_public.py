# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/bench/public/run_public.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 5.2.7 Public agent benchmarks (subsets) (P1, 4 h)
# Priority: P1
# Scheduled Date: Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: P1 runner for the public agent benchmark subsets (DABstep, DA-Code, MLE-bench lite).
#
# Responsibilities:
#   - Load subset task ids.
#   - Run the discovery/data tools on each task.
#   - Write JSON results with exact task ids.
#
# Implementation Steps:
#   1. Implement after P0.
#   2. Record subset scores.
#
# Required Technologies:
#   - Python
#   - Benchmark loaders
#
# Expected Interfaces:
#   - CLI: run_public --suite dabstep|dacode|mlebench
#
# Dependencies:
#   - [WBS 5.2.7 depends on] 2.5.2
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Dataset licences and download sizes.
#
# Acceptance Criteria:
#   - [WBS 5.2.7] Subset scores recorded with exact task ids.
#
# Testing Instructions:
#   - Covered by the owner's module test suite; see docs/testing-strategy.md.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
