# Interview role-play eval

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/tests/eval_interview/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 5.2.2 Discovery tests and AI evaluation (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

5 role-play clients with hidden real needs scored by rubric (human + LLM judge with prompts/judge.v1.md). Results → docs/eval-discovery.md.

## Responsibilities

- Role-play scripts (hidden need, persona, language).
- Rubric and scoring sheet.

## Implementation Steps

1. Write the 5 scripts.
2. Run with live model (budget approved) and record scores.

## Required Technologies

- LLM judge

## Expected Interfaces

- —

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- Judge bias — always pair with a human score.

## Acceptance Criteria

- [WBS 5.2.2] Rubric average recorded; all tests pass in CI.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
