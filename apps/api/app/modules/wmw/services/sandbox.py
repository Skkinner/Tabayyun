# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/services/sandbox.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.1 Script generation and Docker sandbox runner (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Sun 6 Dec 2026 (Days 2–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Docker sandbox runner: run the script in the sandbox container with no network, 512 MB,
#   1 CPU, 30 s timeout, read-only inputs, output dir; capture logs; compare output with expected
#   Excel (services/compare.py). Never runs in the browser or the API process.
#
# Responsibilities:
#   - Create container per run; stream logs as events.
#   - Return AutomationTestResult (status, logs, durations, rowsCompared, mismatches).
#
# Implementation Steps:
#   1. Use the Docker SDK/CLI from the API host (socket access designed with M1).
#   2. Mount /in read-only and /out.
#   3. Enforce limits and timeout.
#   4. pytest with stub script + real container run; security tests (network blocked, timeout).
#
# Required Technologies:
#   - Docker
#   - docker SDK (confirm with M1)
#
# Expected Interfaces:
#   - run_script(script, inputs) -> AutomationTestResult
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
#   - Container image missing → SANDBOX_FAILED.
#   - Infinite loop → killed at 30 s.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Isolation layer (no AI).
#   - Privacy and security: Only sample files mounted; no network; logs scrubbed.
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
