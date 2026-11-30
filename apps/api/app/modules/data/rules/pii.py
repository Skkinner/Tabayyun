# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/data/rules/pii.py
# Module: Data Intelligence
# Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
# Branch: feature/data-intelligence
# WBS Task ID: 3.2.1 Saudi data rules library (Python) (P0, 7 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: PII detection and masking with Presidio plus custom Saudi recognizers (national ID /
#   Iqama, +9665 mobiles, emails, names) — masking happens before any LLM call (PDPL, risk R06).
#   Part of the Saudi data rules library: pure functions that return changes (row, column, before,
#   after, rule id) and never mutate their input.
#
# Responsibilities:
#   - Run Presidio analyzer with custom recognizers from saudi_recognizers.py.
#   - Mask with Presidio anonymizer.
#   - Set Dataset.piiStatus.
#
# Implementation Steps:
#   1. Define the detection function (returns matches with row/column).
#   2. Define the conversion/normalization function returning Change records.
#   3. Register the rule id in registry.py.
#   4. Write unit tests including Arabic text (counts toward the ≥ 40 test target).
#
# Required Technologies:
#   - presidio-analyzer
#   - presidio-anonymizer
#
# Expected Interfaces:
#   - detect_pii(df) -> findings
#   - mask_pii(df, columns) -> list[Change]
#
# Dependencies:
#   - None beyond the shared contracts.
#
# Independent Development Strategy: The rules library and profiling are pure Python and testable
#   from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder),
#   core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead
#   of the approved ProblemStatement from Discovery. The frontend reads
#   features/data-intelligence/mocks until the API is live (per-module data-source switch in
#   lib/api.ts).
#
# Edge Cases:
#   - Arabic names detection quality is limited — document recall.
#   - IDs inside free text.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Deterministic Python — no LLM is used in profiling, cleaning or
#     matching (section 13.3), which keeps results testable.
#   - Privacy and security: Runs locally; no data leaves the server.
#
# Acceptance Criteria:
#   - [WBS 3.2.1] ≥ 40 unit tests; each rule returns changes with row, column, before, after, rule
#     id; never mutates input.
#
# Testing Instructions:
#   - [WBS 3.2.1] pytest (≥ 40 cases incl. Arabic).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 3 (feature/data-intelligence). It must not
#   import internals of modules/discovery or modules/wmw; other modules consume data results only
#   through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes
#   (contracts, core, components, dependencies) go to M1 as integration requests.
