# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: sandbox/Dockerfile
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.6.1 Script generation and Docker sandbox runner (P0, 4.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Sun 6 Dec 2026 (Days 2–6) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Sandbox image for generated scripts: python:3.12-slim + allow-listed libs (pdfplumber,
#   openpyxl, pandas) + Chromium for Playwright (or a separate web image), non-root, no network at
#   runtime (enforced by the runner).
#
# Responsibilities:
#   - Install exactly the packages in allowlist.txt.
#   - Non-root user; /in read-only and /out writable mount points.
#   - No secrets, no package manager usable at runtime.
#
# Implementation Steps:
#   1. Write the Dockerfile.
#   2. Build locally (M4) and in CI.
#   3. Security review by M1 (PR).
#   4. M1 adds the image to Compose (D3).
#
# Required Technologies:
#   - Docker
#   - python:3.12-slim
#
# Expected Interfaces:
#   - Image name configured in settings (SANDBOX_IMAGE).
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
#   - Chromium size — consider splitting into sandbox/web image.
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
# Ownership Boundary: Owned by Member 4; every change requires an M1 security review (PR review by
#   M1, section 15).
