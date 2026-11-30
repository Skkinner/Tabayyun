# Saudi data rules library

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/data/rules/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.2.1 Saudi data rules library (Python) (P0, 7 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Catalogue of rules, their ids, guarantees and tests (≥ 40 unit tests incl. Arabic).

## Responsibilities

- One section per rule file with examples from Demo A.
- Guarantee: pure functions, never mutate input, return Change records.

## Implementation Steps

1. Keep the catalogue in sync with registry.py.

## Required Technologies

- Markdown

## Expected Interfaces

- —

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- —

## Acceptance Criteria

- [WBS 3.2.1] ≥ 40 unit tests; each rule returns changes with row, column, before, after, rule id; never mutates input.

## Testing Instructions

- [WBS 3.2.1] pytest (≥ 40 cases incl. Arabic).

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
