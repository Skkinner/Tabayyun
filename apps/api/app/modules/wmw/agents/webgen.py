# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/agents/webgen.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.3 Web-form automation with Playwright (P0, 3 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Automation Agent (web-form path): generate a Playwright script for form-filling
#   workflows; runs headless Chromium in the sandbox against the local demo form app; stops at the
#   first unexpected screen; never submits without approval (dry-run).
#
# Responsibilities:
#   - Generate Playwright script from steps + CSV mapping.
#   - Dry-run mode by default; screenshot on unexpected page.
#
# Implementation Steps:
#   1. Prompt wmw/webgen.v1.
#   2. Static checks (Playwright allowed only here).
#   3. Run in sandbox/web image.
#   4. Sandbox run test.
#
# Required Technologies:
#   - Playwright
#   - Claude via core.llm
#
# Expected Interfaces:
#   - generate_web_script(opportunity_id) -> AutomationScript
#
# Dependencies:
#   - [WBS 4.6.3 depends on] 4.6.1
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - Network inside sandbox is blocked — the demo form must be served inside the sandbox network
#     namespace (design with M1).
#
# AI / ML Design Notes:
#   - Agent / model purpose: Web form automation (Demo form filled from CSV).
#   - Inputs → outputs: Workflow + CSV schema → Playwright script.
#   - Prompting strategy: webgen.v1: selectors from detected labels, assertion of expected page
#     before each action, stop on mismatch, no submit in dry-run.
#   - Structured output: AutomationScript model.
#   - Model / algorithm selection (from WBS): claude-opus-5-5.
#   - Evaluation metrics: Demo form filled in dry-run; unexpected page stops run.
#   - Human approval: Submit only after explicit approval.
#   - Failure and fallback: Unexpected screen → stop with screenshot.
#   - Mock-mode behaviour: Fixture script + run.
#   - LLM gateway integration: core.llm.
#   - Privacy and security: Only the local demo form, no external sites.
#
# Acceptance Criteria:
#   - [WBS 4.6.3] Demo form filled from a CSV in dry-run; unexpected page stops the run with a
#     screenshot.
#
# Testing Instructions:
#   - [WBS 4.6.3] Sandbox run test.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
