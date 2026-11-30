# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/vision/ui_detector.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.4.4 UI element detection: OmniParser (YOLO) (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec – Sat 5 Dec 2026 (Days 2–5) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: UI element detection with OmniParser (YOLO-based icon/field detector + captioner) on
#   screenshots and keyframes; boxes and labels passed to the vision prompt and shown on the
#   evidence panel.
#
# Responsibilities:
#   - Run detector (worker image).
#   - Return boxes with labels and scores.
#   - Read on-screen text with OmniParser's OCR step (the idea file lists PaddleOCR in the Watch
#     Me Work stack; reuse the PaddleOCR install from the worker image) so each keyframe's text
#     and buttons are known.
#   - Support with/without-detector comparison for the eval.
#
# Implementation Steps:
#   1. Wrap OmniParser loading (lazy).
#   2. Run on an image and normalize boxes.
#   3. pytest on a sample screenshot.
#
# Required Technologies:
#   - OmniParser (YOLO)
#
# Expected Interfaces:
#   - detect_ui(image) -> list[Box(x, y, w, h, label, score)]
#
# Dependencies:
#   - [WBS 4.4.4 depends on] 4.4.1
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - Arabic UI text and RTL layouts.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Find buttons, fields and icons (bootcamp lesson 7-4).
#   - Evaluation metrics: Step accuracy with vs without detector.
#   - Failure and fallback: Detector unavailable → vision prompt without boxes.
#   - Privacy and security: Runs locally.
#   - Pipeline (preprocess → train → evaluate → validate → compare): image → resize → YOLO
#     detection → caption → boxes to prompt.
#
# Acceptance Criteria:
#   - [WBS 4.4.4] Buttons and fields detected on Demo B screenshots; step accuracy compared with
#     and without detector.
#
# Testing Instructions:
#   - [WBS 4.4.4] pytest on sample screenshot.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
