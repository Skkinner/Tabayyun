# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/core/llm.py
# Module: Platform & Core (shared)
# Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
# Branch: feature/platform-foundation
# WBS Task ID: 1.2.2 LLM gateway: Claude + local model (Ollama) (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: The single LLM gateway every module uses (Claude API or local Ollama), with structured
#   outputs, vision, per-route effort, cost logging, prompt versioning and MOCK mode.
#
# Responsibilities:
#   - complete_structured(schema, prompt, images=[], route=..., effort=...) returns a validated
#     Pydantic model.
#   - Claude: anthropic Python SDK, model claude-opus-5-5, client.messages.parse() with the
#     module's Pydantic model.
#   - Effort per route: low (extraction, classification), medium (interview turns, vision), high
#     (report writing, script generation).
#   - Vision: images as content blocks, resized to ≤ 1568 px long edge, PII regions blurred when
#     detected.
#   - Check stop_reason before reading content (refusal, max_tokens); SDK retries 429/5xx; invalid
#     output → one retry then a clean AppError.
#   - Log input/output tokens + estimated cost to llm_calls; store the prompt version with every
#     output.
#   - LLM_MODE=mock: return the calling module's fixture labelled origin "simulated".
#   - LLM_PROVIDER=ollama: open multilingual + vision models through Ollama with JSON-schema
#     output and the same Pydantic validation.
#   - Tool calling (idea file + WBS coverage row "LangGraph, tool calling, human approval steps" →
#     1.2.2): complete_with_tools() lets agents expose plain-Python functions (e.g. Saudi rules,
#     data summaries, UI detector) as tools the model calls; tool results are validated and logged
#     like any other call.
#
# Implementation Steps:
#   1. Define the public function signature first and release a stub on D1 so M2/M4 can code
#      against it.
#   2. Implement mock mode (fixture lookup by module + route key).
#   3. Implement the Claude provider with messages.parse and the stop_reason checks.
#   4. Implement the image helper (resize, blur hook).
#   5. Implement cost logging.
#   6. Implement the Ollama provider behind the same interface.
#   7. Unit tests with a fake client; one manual live smoke call within the approved budget.
#
# Required Technologies:
#   - anthropic Python SDK (claude-opus-5-5)
#   - Ollama
#   - Pydantic v2
#   - Pillow (image resize; confirm with team)
#
# Expected Interfaces:
#   - complete_structured(schema: type[BaseModel], prompt: PromptRef | str, images: list[bytes] =
#     [], *, route: str, effort: "low"|"medium"|"high", module: str) -> BaseModel
#   - origin of result: "ai" (live) or "simulated" (mock)
#   - complete_with_tools(messages, tools: list[ToolSpec], *, route, effort, module) -> final
#     model output + tool-call trace (mock mode replays recorded tool calls)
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
#   - No API key → mock mode automatically.
#   - Image larger than limits → resize; unsupported type → VALIDATION.
#   - Ollama not reachable → UNKNOWN with retry hint.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Shared gateway, not an agent: language and vision calls for the
#     Discovery, Feasibility, Reporting, Workflow Analysis and Automation agents.
#   - Inputs → outputs: Pydantic schema + versioned prompt + optional images → validated Pydantic
#     instance + call log row.
#   - Prompting strategy: Prompts are versioned files resolved through core/prompts/registry.py
#     (e.g. modules/discovery/prompts/interview.v1.md).
#   - Structured output: messages.parse() with the module schema (Claude) / JSON-schema format
#     (Ollama); validation failure → one retry → AppError UNKNOWN.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 for every call; Ollama open
#     multilingual/vision models for on-premises mode.
#   - Evaluation metrics: Same module evals run on both providers; quality differences documented
#     (risk R17).
#   - Human approval: None in the gateway; agents create HumanApprovalRequests.
#   - Failure and fallback: Refusal or max_tokens → clean error with retry hint; module may fall
#     back to a rule-based path.
#   - Mock-mode behaviour: Default in dev/CI; returns module fixtures with origin "simulated".
#   - LLM gateway integration: This file IS the gateway; modules never import the anthropic SDK
#     directly.
#   - Privacy and security: API key only from server settings; modules must mask PII (data rules /
#     vision blur) before calling; never log prompt bodies containing user data in production
#     logs.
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
