# watch-me-work mock fixtures (frontend)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/watch-me-work/mocks/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.1.1 Watch Me Work fixtures (Demo B) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents the frontend fixtures for the watch-me-work feature. Per the instructions, no mock data is fabricated in this skeleton: the owner creates these JSON files, typed against src/contracts, on Day 1.

## Responsibilities

- Planned fixture files:
- analysis.text.json (C1) · analysis.screens.json (C2) · analysis.video.json (C3) · analysis.text-screens.json (C4) · analysis.text-video.json (C5) · analysis.screens-video.json (C6) · analysis.all.json (C7, conflict warning) · analysis.insufficient.json
- workflows.json — Demo B + 3 workflows
- opportunity.demo_b.json — AutomationOpportunity
- script.demo_b.json — AutomationScript
- test-run.failed.json / test-run.passed.json — AutomationTestResult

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

- None beyond the shared contracts.

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Fixtures must never contain real names, IDs or phone numbers.

## Acceptance Criteria

- [WBS 4.1.1] Assets contain no real personal data; expected Excel matches the PDFs.

## Testing Instructions

- [WBS 4.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
