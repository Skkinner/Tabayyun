# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/vision/image_prep.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.4.1 Workflow analysis agent: text + screenshots (P0, 5 h); 4.3.2 Input upload API
#   (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Wed 2 Dec 2026 (Days 1–2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Image preparation before any vision call: resize to ≤ 1568 px long edge and blur PII
#   regions when detected (keyframes kept blurred).
#
# Responsibilities:
#   - Resize.
#   - Blur regions flagged by detector/OCR as PII (IDs, phones, emails, names).
#
# Implementation Steps:
#   1. Implement resize.
#   2. Implement blur given boxes.
#   3. Unit tests.
#
# Required Technologies:
#   - OpenCV
#
# Expected Interfaces:
#   - prepare(image, pii_boxes=[]) -> bytes
#
# Dependencies:
#   - [WBS 4.4.1 depends on] 1.2.2 (MOCK until then)
#   - [WBS 4.3.2 depends on] 1.2.3 (local temp until then)
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - PII detection on images is imperfect — document limits.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Privacy guardrail for vision inputs.
#   - Privacy and security: Mandatory before core.llm calls with images.
#
# Acceptance Criteria:
#   - [WBS 4.4.1] Demo B text-only and screenshots-only produce the 6 expected steps or a
#     clarification; every step has evidence.
#   - [WBS 4.3.2] Rejects bad types/sizes with ErrorCode; recording file removed after analysis
#     (test).
#
# Testing Instructions:
#   - [WBS 4.4.1] Eval on 10 tasks (5.4.2).
#   - [WBS 4.3.2] pytest.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
