# watch-me-work messages (namespace "wmw")

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/watch-me-work/messages/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 5.4.1 Watch Me Work states and Arabic pass (P0, 1 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents en.json / ar.json for the "wmw" namespace. Module messages live inside the module (conflict prevention rule, section 28).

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

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- No hard-coded strings anywhere in the feature (DoD).

## Acceptance Criteria

- [WBS 5.4.1] No hard-coded strings.

## Testing Instructions

- [WBS 5.4.1] Error tests.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
