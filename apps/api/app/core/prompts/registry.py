# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/prompts/registry.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Prompt registry: resolves versioned prompt files (e.g. "discovery/interview.v1") from
#   each module's prompts/ folder and returns text + version id stored with every LLM output.
#
# Responsibilities:
#   - Resolve prompt id → file path under app/modules/<module>/prompts/<name>.v<N>.md.
#   - Return (text, version) so the version is logged in llm_calls and stored with outputs.
#   - Simple template variable substitution (documented placeholders).
#
# Implementation Steps:
#   1. Define the lookup convention.
#   2. Cache loaded prompts.
#   3. Unit-test resolution and missing prompt errors.
#
# Required Technologies:
#   - Python
#
# Expected Interfaces:
#   - get_prompt(module: str, name: str, version: int | None = None) -> (text, version_id)
#
# Dependencies:
#   - [WBS 1.2.2 depends on] 1.2.1
#
# Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
#   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
#   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
#   module already ships; never block on module code — integration with modules happens on Day 6
#   through their public.py / index.ts only.
#
# Edge Cases:
#   - Unknown prompt → AppError at startup check rather than at request time.
#
# Acceptance Criteria:
#   - [WBS 1.2.2] complete_structured(schema, prompt, images=[]) returns a validated model; cost
#     per call logged; with no key, calls return fixtures labeled simulated; the API key is never
#     sent to the browser. The same module code runs on claude and ollama by config only.
#
# Testing Instructions:
#   - [WBS 1.2.2] Unit tests with a fake client; one live smoke call (manual, approved budget).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
#   never edit it directly: they open an integration request (a PR to M1, labelled
#   "integration-request", or "contracts" for contract changes) as described in
#   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
#   modules plug in through their own routers, features and public APIs.
