# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/data/rules/hijri.py
# Module: Data Intelligence
# Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
# Branch: feature/data-intelligence
# WBS Task ID: 3.2.1 Saudi data rules library (Python) (P0, 7 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Hijri vs Gregorian date detection and conversion (Umm al-Qura via hijridate), incl.
#   mixed-calendar columns and day-first Gregorian formats (e.g. 1445/12/09 → 2024-06-15;
#   16/6/2024). Part of the Saudi data rules library: pure functions that return changes (row,
#   column, before, after, rule id) and never mutate their input.
#
# Responsibilities:
#   - Detect the calendar from the year range (e.g. years around 1400–1500 → Hijri, 1900–2100 →
#     Gregorian), per value, and mark hijri_date / mixed_date columns.
#   - Convert Hijri → Gregorian ISO.
#   - Parse ambiguous day-first Gregorian.
#
# Implementation Steps:
#   1. Define the detection function (returns matches with row/column).
#   2. Define the conversion/normalization function returning Change records.
#   3. Register the rule id in registry.py.
#   4. Write unit tests including Arabic text (counts toward the ≥ 40 test target).
#
# Required Technologies:
#   - hijridate
#   - pandas
#
# Expected Interfaces:
#   - detect_calendar(series) -> per-row calendar
#   - convert_hijri(df, column) -> list[Change]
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
#   - Invalid Hijri dates (e.g. day 30 in a 29-day month).
#   - Years that are plausible in both calendars.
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
