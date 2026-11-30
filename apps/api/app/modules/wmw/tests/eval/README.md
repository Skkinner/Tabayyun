# Watch Me Work evaluation

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/wmw/tests/eval/README.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 5.4.2 Watch Me Work tests and AI evaluation (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

10 recorded routine tasks with hand-labeled steps → step accuracy and loop detection; script success rate; sandbox security tests. Results → docs/eval-wmw.md.

## Responsibilities

- Labeling guide.
- Scoring method.

## Implementation Steps

1. Record tasks (data/demo_b/routines).
2. Run and record numbers.

## Required Technologies

- pytest

## Expected Interfaces

- —

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Labels created before running the agent.

## Acceptance Criteria

- [WBS 5.4.2] Eval numbers recorded; security tests pass.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
