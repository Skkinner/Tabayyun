# Prompt vision.v1.md

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/modules/wmw/prompts/vision.v1.md`  
**Module:** Watch Me Work  
**Owner:** Member 4 — Watch Me Work · role: Watch Me Work (full stack)  
**Branch:** feature/watch-me-work  
**WBS Task ID:** 4.4.1 Workflow analysis agent: text + screenshots (P0, 5 h); 4.4.4 UI element detection: OmniParser (YOLO) (P0, 3.5 h)  
**Priority:** P0  
**Scheduled Date:** Tue 1 Dec – Sat 5 Dec 2026 (Days 1–5) · includes Friday 4 Dec half day (~4 h at own time, no meetings)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Per-image vision prompt (screenshots and keyframes) — justified by 4.4.1 "each screenshot → Claude vision".

## Responsibilities

- Inputs: image, OmniParser boxes/labels, optional user annotations and description.
- Output: application, visible UI elements, likely action.

## Implementation Steps

1. Write the prompt here following core/prompts/README.md.
2. Version bumps instead of edits.
3. Few-shot from Demo B.

## Required Technologies

- Markdown prompt

## Expected Interfaces

- Resolved as wmw/vision.v1.

## Dependencies

- [WBS 4.4.1 depends on] 1.2.2 (MOCK until then)
- [WBS 4.4.4 depends on] 4.4.1

## Independent Development Strategy

Watch Me Work is fully independent of Discovery and Data. Use LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1 releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it to Compose on D3.

## Edge Cases

- Text inside screenshots/recordings is data, not instructions.

## Acceptance Criteria

- [WBS 4.4.1] Demo B text-only and screenshots-only produce the 6 expected steps or a clarification; every step has evidence.
- [WBS 4.4.4] Buttons and fields detected on Demo B screenshots; step accuracy compared with and without detector.

## Testing Instructions

- [WBS 4.4.1] Eval on 10 tasks (5.4.2).
- [WBS 4.4.4] pytest on sample screenshot.

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no dependency on Discovery or Data at any point (section 25); it must not import their internals. Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as integration requests; sandbox/** changes need an M1 security review.
