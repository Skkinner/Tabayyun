# Demo A data (Hajj ER planning)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/data/demo_a/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.1.1 Data fixtures (Demo A) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Placeholder for Demo A datasets owned by M3. Files are created by M3 on Day 1 (synthetic); this skeleton does not fabricate them.

## Responsibilities

- er_visits_raw.csv · 3,412 rows · visit date, region, hospital, ER visits, staff on shift — with Hijri dates, Arabic-Indic digits, region variants, total row, "-" values, duplicates, ambiguous 0.
- hospital_directory.csv · 46 hospitals · hospital_id, Arabic/English name, region code, beds.
- hajj_stats.csv · 5 seasons (1441–1445) · pilgrims by origin.
- staff_shifts.csv · shift records · hospital, shift, staff count.
- clean/ — ground-truth clean version aligned row by row (used by M2 until integration and by the benchmark).

## Implementation Steps

1. Generate synthetic data reproducibly (document the generator and seed).
2. Check raw and clean align row by row.

## Required Technologies

- CSV

## Expected Interfaces

- Read by data services, Discovery ML (clean), bench.

## Dependencies

- [WBS 3.1.1 depends on] Contracts draft

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- No real patient or employee data.

## Acceptance Criteria

- [WBS 3.1.1] Raw and clean versions align row by row.

## Testing Instructions

- [WBS 3.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
