# GUI benchmarks (subsets) — P1

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/bench/gui/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 5.4.5 GUI benchmarks (subsets) (P1, 4 h)  
**Priority:** P1  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Step extraction on 20 GUI-World videos and 10 VideoGUI tasks; script generation on 20 OmniACT tasks; 10 Mind2Web form flows; OSWorld documented as future work (needs VMs, P2). Results → docs/gui-benchmarks.md.

## Responsibilities

- Task id lists and scores.

## Implementation Steps

1. Only after P0.

## Required Technologies

- Benchmark datasets

## Expected Interfaces

- —

## Dependencies

- [WBS 5.4.5 depends on] 4.4.1, 4.6.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Folder under bench/ (M3) — ownership exception documented in docs/open-questions.md.

## Acceptance Criteria

- [WBS 5.4.5] Subset scores recorded with task ids.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
