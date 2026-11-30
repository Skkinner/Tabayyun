# Platform messages (en.json / ar.json)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/messages/platform/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents the platform message namespace. en.json and ar.json in this folder are valid minimal JSON placeholders; the real keys are added by M1 as pages are built.

## Responsibilities

- Namespace "platform": shell, sidebar, header, landing, dashboard, projects, settings, shared components, ErrorCode messages.
- Every key must exist in both files.

## Implementation Steps

1. Add keys while implementing each platform page.
2. Arabic text is a full translation reviewed by a native speaker.
3. Run the missing-key test in CI.

## Required Technologies

- next-intl

## Expected Interfaces

- JSON objects keyed by component/page.

## Dependencies

- [WBS 1.1.4 depends on] 1.1.2

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- Plural rules in Arabic (zero, one, two, few, many, other) use ICU messages.

## Acceptance Criteria

- [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell; events.emit() accepts AgentEvent.

## Testing Instructions

- [WBS 1.1.4] Locale persistence test.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
