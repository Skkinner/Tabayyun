# Sandbox web automation

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `sandbox/web/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.6.3 Web-form automation with Playwright (P0, 3 h)  
**Priority:** P0  
**Scheduled Date:** Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Web-form path: headless Chromium + Playwright inside the sandbox against a local demo form app; dry-run; stop at the first unexpected screen with a screenshot.

## Responsibilities

- Demo form app served inside the sandbox (no external network).
- CSV-driven form filling in dry-run.

## Implementation Steps

1. Design the demo form (sandbox/web/demo-form).
2. Build the web sandbox variant.
3. Sandbox run test.

## Required Technologies

- Playwright
- Chromium

## Expected Interfaces

- —

## Dependencies

- [WBS 4.6.3 depends on] 4.6.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Network-off containers still need loopback for the local form.

## Acceptance Criteria

- [WBS 4.6.3] Demo form filled from a CSV in dry-run; unexpected page stops the run with a screenshot.

## Testing Instructions

- [WBS 4.6.3] Sandbox run test.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
