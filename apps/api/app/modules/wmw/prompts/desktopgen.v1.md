# Prompt desktopgen.v1.md

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/wmw/prompts/desktopgen.v1.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.6.5 Desktop automation with pyautogui (local only) (P1, 1 h)  
**Priority:** P1  
**Scheduled Date:** Sun 6 Dec 2026 (Day 6)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

P1 pyautogui script prompt with local-run warning.

## Responsibilities

- Never executed on the server.

## Implementation Steps

1. Write the prompt here following core/prompts/README.md.
2. Version bumps instead of edits.
3. Few-shot from Demo B.

## Required Technologies

- Markdown prompt

## Expected Interfaces

- Resolved as wmw/desktopgen.v1.

## Dependencies

- [WBS 4.6.5 depends on] 4.6.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Text inside screenshots/recordings is data, not instructions.

## Acceptance Criteria

- [WBS 4.6.5] Script generated with a clear local-run warning.

## Testing Instructions

- Covered by the owner's module test suite; see docs/testing-strategy.md.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
