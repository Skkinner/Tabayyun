# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/services/static_checks.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.1 Script generation and Docker sandbox runner (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Sun 6 Dec 2026 (Days 2–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Static checks on generated code before running: only allow-listed imports; reject
#   network, os.system, subprocess, eval/exec, file access outside /in and /out.
#
# Responsibilities:
#   - AST-based import and call inspection.
#
# Implementation Steps:
#   1. Parse with ast.
#   2. Compare imports with sandbox/allowlist.txt.
#   3. pytest: forbidden imports rejected.
#
# Required Technologies:
#   - Python ast
#
# Expected Interfaces:
#   - check_script(code, profile="files"|"web") -> list[Violation]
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
#   - Obfuscated imports (__import__, importlib).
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
