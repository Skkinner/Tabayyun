# Real messy Saudi files

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/data/real/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.1.3 Collect real messy Saudi files (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Placeholder for 10–15 public files from the Saudi Open Data Platform, GASTAT (incl. Hajj statistics) and the MOH Statistical Yearbook, kept as test inputs. Error inventory → docs/error-inventory.md.

## Responsibilities

- Each file: source URL, licence note, error types found.

## Implementation Steps

1. Download manually; record metadata here.

## Required Technologies

- CSV / XLSX / PDF

## Expected Interfaces

- Used by 3.2.2 tests.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- Licence restrictions — commit only if allowed.

## Acceptance Criteria

- [WBS 3.1.3] Each file has source URL, licence note and its error types.

## Testing Instructions

- [WBS 3.1.3] Used by 3.2.2 tests.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
