# features/watch-me-work

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/watch-me-work/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.1.2 Routes, router and schemas skeleton (P0, 1 h); 5.4.4 Watch Me Work regression and README (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at own time, no meetings)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Frontend half of the M4 vertical slice. Structure (section 14): components hooks services mocks store messages tests index.ts.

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

- [WBS 4.1.2 depends on] 1.1.2
- [WBS 5.4.4 depends on] 5.5.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Never import from another feature's internals.

## Acceptance Criteria

- [WBS 4.1.2] Routes reachable; OpenAPI shows endpoints.
- [WBS 5.4.4] README complete; Demo B passes on production.

## Testing Instructions

- [WBS 4.1.2] Smoke tests.
- [WBS 5.4.4] Regression checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
