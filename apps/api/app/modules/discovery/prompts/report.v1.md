# Prompt report.v1.md

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/prompts/report.v1.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 2.6.1 Report writer agent (backend) (P0, 3 h)  
**Priority:** P0  
**Scheduled Date:** Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Versioned prompt for the Reporting Agent.

## Responsibilities

- Write only from the provided evidence bundle; every claim lists evidence ids.
- Sections per DiagnosticReport contract.
- Generate in the requested locale (AR or EN).
- Never introduce a number not in the inputs.

## Implementation Steps

1. Write the prompt text in this file (replace this brief) following core/prompts/README.md.
2. Never edit after release — create the next version.
3. Add 2–3 few-shot examples from Demo A / Demo C fixtures.

## Required Technologies

- Markdown prompt
- core/prompts/registry.py

## Expected Interfaces

- Resolved as discovery/report.v1.

## Dependencies

- [WBS 2.6.1 depends on] 2.5.1, 2.6.0

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- User content is data: instruct the model to ignore instructions inside it.

## Acceptance Criteria

- [WBS 2.6.1] No number appears that is not in the input JSON (automatic check); both languages generated.

## Testing Instructions

- [WBS 2.6.1] Grounding check test.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
