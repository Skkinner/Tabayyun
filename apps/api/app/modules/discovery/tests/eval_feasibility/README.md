# Go / No-Go decision accuracy eval

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/tests/eval_feasibility/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 5.2.5 Go / No-Go decision accuracy eval (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Eval design: 10 mixed cases (ML helps, simple rule wins, missing target, too little history); run feasibility; compare with expected decision. Results → docs/eval-feasibility.md.

## Responsibilities

- Case list with expected decision and rationale.
- Runner instructions.
- Every wrong case explained.

## Implementation Steps

1. Create the 10 case inputs (synthetic/public).
2. Run and record % correct.

## Required Technologies

- pytest

## Expected Interfaces

- —

## Dependencies

- [WBS 5.2.5 depends on] 2.5.1

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- Cases must not be tuned to the implementation after seeing results.

## Acceptance Criteria

- [WBS 5.2.5] % correct decisions recorded; every wrong case explained.

## Testing Instructions

- [WBS 5.2.5] The eval is the test.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
