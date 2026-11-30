# data-intelligence mock fixtures (frontend)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/data-intelligence/mocks/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.1.1 Data fixtures (Demo A) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents the frontend fixtures for the data-intelligence feature. Per the instructions, no mock data is fabricated in this skeleton: the owner creates these JSON files, typed against src/contracts, on Day 1.

## Responsibilities

- Planned fixture files:
- datasets.demo_a.json — Dataset[] for er_visits_raw, hospital_directory, hajj_stats, staff_shifts + one failed upload
- quality.demo_a.json — QualityReport with the 8 Saudi issue types
- cleaning.demo_a.json — CleaningResult with 8 operations (2 ambiguous) and cell changes
- integration.demo_a.json — IntegrationResult with 12 match candidates
- bench.results.json — shape of GET /api/bench/results

## Implementation Steps

1. Create each JSON file with realistic but synthetic/public data (no real personal data).
2. Use the SAME JSON as the backend fixtures folder (single source) so frontend mocks and backend MOCK mode agree.
3. Add a type-check test that imports each fixture as its contract type.

## Required Technologies

- JSON
- TypeScript contracts

## Expected Interfaces

- Imported only by this feature's *.mock service.

## Dependencies

- [WBS 3.1.1 depends on] Contracts draft

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- Fixtures must never contain real names, IDs or phone numbers.

## Acceptance Criteria

- [WBS 3.1.1] Raw and clean versions align row by row.

## Testing Instructions

- [WBS 3.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
