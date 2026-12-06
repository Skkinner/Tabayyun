# platform mock fixtures (frontend)

> Implementation brief derived from `talia-full-stack-plan-wbs.html` (kept for reference).

**File:** `apps/web/src/features/platform/mocks/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)  
**Priority:** P0  
**Scheduled Date:** Sat 5 Dec 2026 (Day 5)  
**Status:** Implemented — WBS 1.3.4 (Sat 5 Dec)  

## What is here

- `dashboard.seed.json` — ModuleSummary for discovery, data and wmw; pending HumanApprovalRequests; 12 AgentEvents across the agents; the simulated hours-saved estimate.
- The 6 seeded projects (Demo A, Demo C and 4 more across statuses) live in `src/lib/fixtures/projects.seed.json`, because `lib/project-repository.ts` seeds the in-memory adapter that M2/M3 also use and lib may not import a feature folder.
- Everything served from these seeds carries origin `"simulated"` (Simulated badge).

## Purpose

Documents the frontend fixtures for the platform feature. Per the instructions, no mock data is fabricated in this skeleton: the owner creates these JSON files, typed against src/contracts, on Day 1.

## Responsibilities

- Planned fixture files:
- projects.seed.json — Demo A and Demo C projects (+ 4 more across statuses for /projects: 6 total)
- events.seed.json — 12 AgentEvents across the 8 agents
- summaries.seed.json — ModuleSummary for discovery, data, wmw
- approvals.seed.json — pending HumanApprovalRequests

## Implementation Steps

1. Create each JSON file with realistic but synthetic/public data (no real personal data).
2. Seed counts follow page specs P02/P03.
3. Add a type-check test that imports each fixture as its contract type.

## Required Technologies

- JSON
- TypeScript contracts

## Expected Interfaces

- Imported only by this feature's *.mock service.

## Dependencies

- [WBS 1.3.4 depends on] 1.2.1, 1.3.3

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- Fixtures must never contain real names, IDs or phone numbers.

## Acceptance Criteria

- [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere; actions persist in the database.

## Testing Instructions

- [WBS 1.3.4] Component + API integration tests.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
