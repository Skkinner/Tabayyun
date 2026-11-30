# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/agents/scriptgen.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.1 Script generation and Docker sandbox runner (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Sun 6 Dec 2026 (Days 2–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Automation Agent (files path): Claude writes a Python script limited to the allow-list
#   (pdfplumber, openpyxl, pandas, pathlib) from the confirmed workflow; one automatic repair
#   attempt on failure.
#
# Responsibilities:
#   - Generate AutomationScript (code, libraries, entryPoint, inputs, outputs, version).
#   - Run services/static_checks.py before any execution.
#   - On sandbox failure: send logs to prompt scriptgen_repair.v1 once, then stop.
#
# Implementation Steps:
#   1. Prompt wmw/scriptgen.v1 (high effort) with confirmed steps + sample input description.
#   2. Validate output schema.
#   3. Static checks.
#   4. Hand to services/sandbox.py.
#   5. Repair once on failure.
#   6. pytest with a stub script + real container run.
#
# Required Technologies:
#   - Claude via core.llm
#   - pdfplumber
#   - openpyxl
#   - pandas
#
# Expected Interfaces:
#   - generate_script(opportunity_id) -> AutomationScript
#   - repair_script(script_id, logs) -> AutomationScript
#
# Dependencies:
#   - [WBS 4.6.1 depends on] 4.4.1
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - Model returns forbidden imports → rejected by static checks.
#   - Hijri invoice dates (step 4 inferred) handled by the script.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Turn a confirmed workflow into a safe, runnable automation script.
#   - Inputs → outputs: Confirmed Workflow + opportunity → AutomationScript.
#   - Prompting strategy: scriptgen.v1: allow-listed imports only, read inputs from /in
#     (read-only), write to /out, no network, deterministic output; repair prompt includes error
#     logs.
#   - Structured output: AutomationScript model.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 high effort.
#   - Evaluation metrics: % tasks fully automated; rows matching (Demo B ≥ 9/10).
#   - Human approval: User approves automation on the lab page; nothing runs outside the sandbox.
#   - Failure and fallback: Static check fails → reject before running; second failure → show
#     logs, no further retries.
#   - Mock-mode behaviour: script.demo_b fixture; test-run failed then passed.
#   - LLM gateway integration: core.llm.complete_structured().
#   - Privacy and security: Only sample files (synthetic) go to the sandbox; code never runs in
#     the browser or API process.
#
# Acceptance Criteria:
#   - [WBS 4.6.1] Demo B script processes 10 invoices with ≥ 9/10 rows matching; forbidden imports
#     rejected before running; never runs in the browser or the API process.
#
# Testing Instructions:
#   - [WBS 4.6.1] pytest with stub script + real container run.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
