# Demo B assets (invoice processing)

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/data/demo_b/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.1.1 Watch Me Work fixtures (Demo B) (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec 2026 (Day 1)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Placeholder for Demo B assets owned by M4 — recorded/created by the team, no personal data; not fabricated by this skeleton.

## Responsibilities

- task.txt — "Every day, an employee receives PDF invoices and manually copies the invoice date, invoice number, and total amount into Excel." Tools: Outlook, Adobe Reader, Excel; 120 invoices/day; ~25 s each.
- screenshots/01–05 — Outlook attachment list, invoice PDF open, invoice number selected, Excel row 17, Excel with pasted total.
- invoice_routine.mp4 — 5:02, 1920×1080, 14 keyframes, 11 repeats of a 6-step loop.
- invoices/ — 10 sample invoice PDFs; expected.xlsx — expected Excel output.
- routines/ — 10 recorded routine tasks with hand-labeled steps for eval 5.4.2.
- demo-form data CSV for the Playwright path (4.6.3).

## Implementation Steps

1. Record and create on Day 1.
2. Check expected Excel matches the PDFs.

## Required Technologies

- PDF
- XLSX
- MP4
- PNG

## Expected Interfaces

- Read by wmw services, sandbox tests and evals.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Binary assets may need Git LFS — decide with M1.

## Acceptance Criteria

- [WBS 4.1.1] Assets contain no real personal data; expected Excel matches the PDFs.

## Testing Instructions

- [WBS 4.1.1] Fixture checks.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
