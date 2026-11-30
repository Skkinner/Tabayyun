# features/data-intelligence

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/data-intelligence/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 3.1.2 Routes, router and schemas skeleton (P0, 1 h); 5.3.3 Data regression and README (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at own time, no meetings)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Frontend half of the M3 vertical slice. Structure (section 14): components hooks services mocks store messages tests index.ts.

## Responsibilities

- components/<page>/ — one sub-folder per page.
- hooks/ — data hooks used by pages.
- services/ — mock and API implementations behind one interface.
- mocks/ — fixtures (documented, created by owner).
- store/ — Zustand UI state.
- messages/ — en/ar strings.
- tests/ — Vitest tests.
- index.ts — the only public import surface.

## Implementation Steps

1. Start in mock mode on Day 1; flip to API by config when your backend endpoints return real results (Day 3 goal).
2. Keep pages in src/app thin.

## Required Technologies

- Next.js
- Tailwind
- next-intl
- Zustand
- Vitest

## Expected Interfaces

- index.ts

## Dependencies

- [WBS 3.1.2 depends on] 1.1.2
- [WBS 5.3.3 depends on] 5.5.1

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- Never import from another feature's internals.

## Acceptance Criteria

- [WBS 3.1.2] Routes reachable; OpenAPI shows data endpoints.
- [WBS 5.3.3] README complete.

## Testing Instructions

- [WBS 3.1.2] Smoke tests.
- [WBS 5.3.3] Regression checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
