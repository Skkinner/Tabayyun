# discovery messages (namespace "discovery")

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/web/src/features/discovery/messages/README.md`  
**Module:** AI Discovery & Feasibility  
**Owner:** Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)  
**Branch:** feature/ai-discovery  
**WBS Task ID:** 5.2.1 Discovery states and Arabic pass (P0, 1 h)  
**Priority:** P0  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Documents en.json / ar.json for the "discovery" namespace. Module messages live inside the module (conflict prevention rule, section 28).

## Responsibilities

- Every visible string of this feature, keyed by component.
- Arabic is a full translation; ICU plurals for Arabic.

## Implementation Steps

1. Add keys as components are built.
2. Keep keys identical in both files (CI test).
3. Code, file names and numbers stay LTR.

## Required Technologies

- next-intl

## Expected Interfaces

- Loaded by src/i18n/request.ts under the namespace.

## Dependencies

- None beyond the shared contracts.

## Independent Development Strategy

Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals until M1 releases them (D2/D3) — same function names and signatures, so switching is an import change only. Train and test on apps/api/data/demo_a clean fixture until data.public.get_clean_dataset() is wired on Day 6.

## Edge Cases

- No hard-coded strings anywhere in the feature (DoD).

## Acceptance Criteria

- [WBS 5.2.1] No hard-coded strings; LLM failure shows a clear retry.

## Testing Instructions

- [WBS 5.2.1] Error tests.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 2 (feature/ai-discovery). It must not import internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work; cross-module data is read only through data.public (backend) or the other feature's index.ts (frontend). Changes needed in shared files (contracts, core, components, lib, package.json, pyproject.toml) are requested from M1 as integration requests.
