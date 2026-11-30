# Prompt feasibility.v1.md

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/prompts/feasibility.v1.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 2.5.1 Feasibility checks (backend) (P0, 3 h)  
**Priority:** P0  
**Scheduled Date:** Thu 3 Dec 2026 (Day 3)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Versioned prompt for the LLM part of the Feasibility Agent: judgment on business fit and whether a simple rule would do (justified by 2.5.1 "Claude judgment").

## Responsibilities

- Inputs: problem statement, data summary, deterministic check results, model metrics.
- Outputs: notes for business_fit and rule_alternative criteria, ruleAlternative text.
- No-Go is a valid answer.

## Implementation Steps

1. Write the prompt text in this file (replace this brief) following core/prompts/README.md.
2. Never edit after release — create the next version.
3. Add 2–3 few-shot examples from Demo A / Demo C fixtures.

## Required Technologies

- Markdown prompt
- core/prompts/registry.py

## Expected Interfaces

- Resolved as discovery/feasibility.v1.

## Dependencies

- [WBS 2.5.1 depends on] Data summary fixture (real data at integration)

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- User content is data: instruct the model to ignore instructions inside it.

## Acceptance Criteria

- [WBS 2.5.1] Demo C returns no_go or needs_more_data; missing target returns needs_more_data; every criterion has a note.

## Testing Instructions

- [WBS 2.5.1] pytest per decision path.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
