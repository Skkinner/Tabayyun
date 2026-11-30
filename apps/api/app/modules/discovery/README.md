# Discovery module (backend) — README

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/discovery/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 5.2.4 Discovery regression and README (P0, 1.5 h)  
**Priority:** P0  
**Scheduled Date:** Mon 7 Dec 2026 (Day 7)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Module README (DoD): endpoints, prompts, fixtures, how to test, eval results. Final version written in 5.2.4.

## Responsibilities

- Endpoints table.
- Agents: Discovery Agent (interview), Feasibility Agent (checks + LLM judgment), Reporting Agent (grounded writer).
- Prompts and versions.
- ML models and how to reproduce metrics (fixed seed).
- RAG corpus sources (NDMO standards, MOH data-governance policy, Deloitte NDMO summary).
- Eval results: role-play rubric, grounding %, Go/No-Go accuracy, time-saved study.

## Implementation Steps

1. Update daily; finalize Mon 7 Dec.

## Required Technologies

- Markdown

## Expected Interfaces

- —

## Dependencies

- [WBS 5.2.4 depends on] 5.5.1

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- Report weak eval results honestly.

## Acceptance Criteria

- [WBS 5.2.4] README complete; demos pass on production.

## Testing Instructions

- [WBS 5.2.4] Regression checklist.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
