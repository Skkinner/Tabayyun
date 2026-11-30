# data-intelligence messages (namespace "data")

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/data-intelligence/messages/README.md`  
**Module:** Data Intelligence  
**Owner:** Member 3 — Data Intelligence · role: Data Intelligence (full stack)  
**Branch:** feature/data-intelligence  
**WBS Task ID:** 5.3.1 Data states, Arabic pass and tests (P0, 1 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents en.json / ar.json for the "data" namespace. Module messages live inside the module (conflict prevention rule, section 28).

## Responsibilities

- Every visible string of this feature, keyed by component.
- Arabic is a full translation; ICU plurals for Arabic.

## Implementation Steps

1. Add keys as components are built.
2. Keep keys identical in both files (CI test).
3. Code, file names and numbers stay LTR.

## Required Technologies

- next-intl

## Expected Interfaces

- Loaded by src/i18n/request.ts under the namespace.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

The rules library and profiling are pure Python and testable from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder), core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead of the approved ProblemStatement from Discovery. The frontend reads features/data-intelligence/mocks until the API is live (per-module data-source switch in lib/api.ts).

## Edge Cases

- No hard-coded strings anywhere in the feature (DoD).

## Acceptance Criteria

- [WBS 5.3.1] Tests pass in CI.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 3 (feature/data-intelligence). It must not import internals of modules/discovery or modules/wmw; other modules consume data results only through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes (contracts, core, components, dependencies) go to M1 as integration requests.
