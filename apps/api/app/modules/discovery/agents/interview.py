# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/agents/interview.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.3.1 Interview agent (LangGraph + Claude) (P0, 5.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Discovery Agent: LangGraph interview that finds the real business need and builds the
#   ProblemStatement live.
#
# Responsibilities:
#   - State graph nodes: ask → extract → check_missing → clarify → summarize; state = messages +
#     ProblemStatement.
#   - Each turn: structured output {reply, kind, fieldsUpdated, problemPatch, missing[]} validated
#     by Pydantic.
#   - Slot filling over the 10+ ProblemStatementFields; detect vague answers → clarification.
#   - Never invent facts: every field quotes or paraphrases the user.
#   - Reply in Arabic or English following the user.
#   - Emit an AgentEvent per node (agent "discovery").
#   - Question plan follows ML problem framing (bootcamp lesson 4-1): what decision is made, how
#     often, who makes it, what a wrong decision costs (idea file, "Ask · intake").
#   - Tool calling: extraction may use gateway tool calls (e.g. a tool that records a
#     ProblemStatement field with the quoted user text) instead of free text.
#
# Implementation Steps:
#   1. Define the typed graph state.
#   2. Write node functions: ask (choose next missing field), extract (LLM structured output),
#      check_missing, clarify (vague answers), summarize.
#   3. Call core.llm.complete_structured() with prompt discovery/interview.v1 (effort medium).
#   4. Apply problemPatch to the draft ProblemStatement and persist each turn.
#   5. Emit events per node.
#   6. Record LLM responses for tests; build 5 role-play scripts for eval 5.2.2.
#
# Required Technologies:
#   - LangGraph
#   - Claude via core.llm (claude-opus-5-5)
#   - Pydantic v2
#
# Expected Interfaces:
#   - run_turn(project_id: str, user_text: str) -> (InterviewMessage, ProblemStatement)
#   - LangGraph graph object built by a factory
#
# Dependencies:
#   - [WBS 2.3.1 depends on] 1.2.2 (MOCK mode until then)
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - User answers in one word / "I don't know" → clarification, not invented values.
#   - User switches language mid-interview.
#   - User asks the agent to skip questions → mark fields missing.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Turn a vague request ("a dashboard for ERs during Hajj") into the
#     real need (forecast ER visits per hospital per shift 14 days ahead).
#   - Inputs → outputs: Chat history + current draft ProblemStatement → agent reply
#     (question/clarification/summary) + ProblemStatement patch.
#   - Prompting strategy: System prompt in prompts/interview.v1.md: consultant persona, one
#     question per turn, slot list, vagueness detection, language mirroring, cite-the-user rule,
#     few-shot from Demo A/C.
#   - Structured output: Pydantic turn model validated every turn; invalid → one retry (gateway) →
#     clean error.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 via the gateway (medium effort);
#     Ollama provider for on-prem mode.
#   - Evaluation metrics: Demo A reaches target need in ≤ 8 turns; rubric score on 5 role-play
#     clients (human + LLM judge).
#   - Human approval: Final statement goes to the problem approval gate (2.4.1).
#   - Failure and fallback: LLM failure → error with retry in UI; mock mode → scripted questions +
#     keyword extraction.
#   - Mock-mode behaviour: Fixtures interview.demo_a/demo_c; origin simulated.
#   - LLM gateway integration: Only core.llm.complete_structured(); no direct SDK import.
#   - Privacy and security: User answers may contain names — do not send uploaded data here; keep
#     PII out of logs.
#
# Acceptance Criteria:
#   - [WBS 2.3.1] Demo A conversation reaches the target need in ≤ 8 turns; every extracted field
#     quotes or paraphrases the user; works in Arabic.
#
# Testing Instructions:
#   - [WBS 2.3.1] pytest with recorded responses; 5 role-play scripts (eval 5.2.2).
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
