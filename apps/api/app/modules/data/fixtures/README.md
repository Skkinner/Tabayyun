# Data fixtures (backend)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/data/fixtures/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.1.1 Data fixtures (Demo A) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents backend fixtures for MOCK mode and tests. Demo A raw/clean CSVs live in apps/api/data/demo_a; JSON fixtures here are created by M3 on Day 1 (not fabricated by this skeleton).

## Responsibilities

- datasets.demo_a.json, quality.demo_a.json, cleaning.demo_a.json, integration.demo_a.json, bench.results.json, summary.json.
- Labeled match pairs for test_matching.py.

## Implementation Steps

1. Create and validate with test_schemas.py.

## Required Technologies

- JSON

## Expected Interfaces

- Loaded by stubs/tests and frontend mocks.

## Dependencies

- [WBS 3.1.1 depends on] Contracts draft

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- Synthetic data only.

## Acceptance Criteria

- [WBS 3.1.1] Raw and clean versions align row by row.

## Testing Instructions

- [WBS 3.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
