# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/agents/desktopgen.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.5 Desktop automation with pyautogui (local only) (P1, 1 h)
# Priority: P1
# Scheduled Date: Sun 6 Dec 2026 (Day 6)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: P1 — Automation Agent (desktop path): generate a pyautogui script the employee runs
#   locally after review; never executed by the server.
#
# Responsibilities:
#   - Generate script with a clear local-run warning header.
#   - Never sent to the sandbox.
#
# Implementation Steps:
#   1. Prompt wmw/desktopgen.v1.
#   2. Return as downloadable script only.
#
# Required Technologies:
#   - pyautogui (generated code only)
#   - Claude via core.llm
#
# Expected Interfaces:
#   - generate_desktop_script(opportunity_id) -> AutomationScript
#
# Dependencies:
#   - [WBS 4.6.5 depends on] 4.6.1
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - Screen resolution differences.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Desktop-only apps.
#   - Human approval: Employee reviews and runs locally.
#   - Failure and fallback: —
#   - Mock-mode behaviour: Fixture script.
#   - Privacy and security: Server never executes it.
#
# Acceptance Criteria:
#   - [WBS 4.6.5] Script generated with a clear local-run warning.
#
# Testing Instructions:
#   - Covered by the owner's module test suite; see docs/testing-strategy.md.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
