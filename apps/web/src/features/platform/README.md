# features/platform

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/platform/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h); 1.3.7 Landing page (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Member 1 feature folder: landing, dashboard, projects, settings and navigation.

## Responsibilities

- Owns components/{landing,dashboard,projects,settings}, hooks, services, store, mocks, tests, navigation.ts, index.ts.
- Platform messages live in src/messages/platform (not here).

## Implementation Steps

1. Build in WBS order: 1.3.4 dashboard/projects (D5), 1.3.6 settings (D5), 1.3.7 landing (D6), 1.3.8 preview (P1).

## Required Technologies

- Next.js
- Tailwind
- next-intl
- Zustand
- Recharts
- TanStack Table

## Expected Interfaces

- index.ts

## Dependencies

- [WBS 1.3.4 depends on] 1.2.1, 1.3.3
- [WBS 1.3.7 depends on] 1.3.2

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- No login anywhere.

## Acceptance Criteria

- [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere; actions persist in the database.
- [WBS 1.3.7] Enter Workspace → /dashboard; a11y ≥ 90; full Arabic version.

## Testing Instructions

- [WBS 1.3.4] Component + API integration tests.
- [WBS 1.3.7] Visual review EN/AR.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
