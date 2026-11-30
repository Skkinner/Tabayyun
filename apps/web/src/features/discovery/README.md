# features/discovery

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/discovery/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 2.1.2 Routes, router and schemas skeleton (P0, 1.5 h); 5.2.4 Discovery regression and README (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Mon 7 Dec 2026 (Days 1–7) · includes Friday 4 Dec half day (~4 h at own time, no meetings)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Frontend half of the M2 vertical slice. Structure (section 14): components hooks services mocks store messages tests index.ts.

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

- [WBS 2.1.2 depends on] 1.1.2
- [WBS 5.2.4 depends on] 5.5.1

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- Never import from another feature's internals.

## Acceptance Criteria

- [WBS 2.1.2] Routes reachable; OpenAPI shows discovery endpoints.
- [WBS 5.2.4] README complete; demos pass on production.

## Testing Instructions

- [WBS 2.1.2] Render + API smoke tests.
- [WBS 5.2.4] Regression checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
