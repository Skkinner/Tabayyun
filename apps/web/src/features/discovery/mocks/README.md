# discovery mock fixtures (frontend)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/discovery/mocks/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 2.1.1 Discovery fixtures and mock services (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents the frontend fixtures for the discovery feature. Per the instructions, no mock data is fabricated in this skeleton: the owner creates these JSON files, typed against src/contracts, on Day 1.

## Responsibilities

- Planned fixture files:
- interview.demo_a.json / interview.demo_c.json — scripted InterviewMessage[]
- problem.demo_a.json / problem.demo_c.json — ProblemStatement
- feasibility.go.json / feasibility.no_go.json / feasibility.needs_more_data.json — FeasibilityResult
- report.en.json / report.ar.json — DiagnosticReport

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

- [WBS 2.1.1 depends on] Contracts draft

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- Fixtures must never contain real names, IDs or phone numbers.

## Acceptance Criteria

- [WBS 2.1.1] Fixtures type-check; the same JSON feeds frontend mocks and backend MOCK mode.

## Testing Instructions

- [WBS 2.1.1] Service unit tests.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
