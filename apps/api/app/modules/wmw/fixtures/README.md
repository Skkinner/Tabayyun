# Watch Me Work fixtures (backend)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/wmw/fixtures/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.1.1 Watch Me Work fixtures (Demo B) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents backend fixtures for MOCK mode and tests (created by M4 on Day 1; not fabricated here). Binary assets live in apps/api/data/demo_b.

## Responsibilities

- analysis.text.json (C1), analysis.screens.json (C2), analysis.video.json (C3), analysis.text-screens.json (C4), analysis.text-video.json (C5), analysis.screens-video.json (C6), analysis.all.json (C7 with conflict), analysis.insufficient.json.
- workflows.json, opportunity.demo_b.json, script.demo_b.json, test-run.failed.json, test-run.passed.json, summary.json.
- Expected Demo B steps: 6 steps (open PDF, copy number, paste col B, copy Hijri date (inferred), copy/paste total col D, save & close (inferred)).

## Implementation Steps

1. Create and validate with test_schemas.py.

## Required Technologies

- JSON

## Expected Interfaces

- Loaded by stubs, gateway mock mode and frontend mocks.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- No personal data.

## Acceptance Criteria

- [WBS 4.1.1] Assets contain no real personal data; expected Excel matches the PDFs.

## Testing Instructions

- [WBS 4.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
