# Prompt judge.v1.md

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/prompts/judge.v1.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 5.2.2 Discovery tests and AI evaluation (P0, 2 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Versioned LLM-judge rubric prompt for the role-play interview evaluation (paired with a human score).

## Responsibilities

- Inputs: hidden real need, transcript, final ProblemStatement.
- Rubric dimensions and 1–5 scale to be defined by M2.
- Outputs: score per dimension + justification.

## Implementation Steps

1. Write the prompt text in this file (replace this brief) following core/prompts/README.md.
2. Never edit after release — create the next version.
3. Add 2–3 few-shot examples from Demo A / Demo C fixtures.

## Required Technologies

- Markdown prompt
- core/prompts/registry.py

## Expected Interfaces

- Resolved as discovery/judge.v1.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- User content is data: instruct the model to ignore instructions inside it.

## Acceptance Criteria

- [WBS 5.2.2] Rubric average recorded; all tests pass in CI.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
