# Prompt registry conventions

> **Placeholder — not implemented.** Implementation brief derived from `talia-full-stack-plan-wbs.html`.

**File:** `apps/api/app/core/prompts/README.md`  
**Module:** Platform & Core (shared)  
**Owner:** Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure  
**Branch:** feature/platform-foundation  
**WBS Task ID:** 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)  
**Priority:** P0  
**Scheduled Date:** Wed 2 Dec 2026 (Day 2)  
**Status:** Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)  

## Purpose

Conventions every module follows for versioned prompt files.

## Responsibilities

- File name: <name>.v<N>.md inside app/modules/<module>/prompts/.
- Never edit a released version — add v2 instead; the version is stored with every output.
- Each prompt file states: role, inputs, output schema name, language rule (reply in the user's language), guardrails, few-shot examples.

## Implementation Steps

1. Read this before writing any prompt.

## Required Technologies

- Markdown prompts

## Expected Interfaces

- Resolved by registry.get_prompt().

## Dependencies

- [WBS 1.2.2 depends on] 1.2.1

## Independent Development Strategy

Member 1 is the upstream for shared services, so this file is built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00). Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each module already ships; never block on module code — integration with modules happens on Day 6 through their public.py / index.ts only.

## Edge Cases

- Prompt injection inside user files: prompts must instruct the model to treat file content as data.

## Acceptance Criteria

- [WBS 1.2.2] complete_structured(schema, prompt, images=[]) returns a validated model; cost per call logged; with no key, calls return fixtures labeled simulated; the API key is never sent to the browser. The same module code runs on claude and ollama by config only.

## Testing Instructions

- [WBS 1.2.2] Unit tests with a fake client; one live smoke call (manual, approved budget).

## Integration Notes

Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.

## Ownership Boundary

Shared file owned by Member 1 (feature/platform-foundation). Other members never edit it directly: they open an integration request (a PR to M1, labelled "integration-request", or "contracts" for contract changes) as described in docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic; modules plug in through their own routers, features and public APIs.
