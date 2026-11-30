# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/services/inputs.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.3.2 Input upload API (P0, 1.5 h)
# Priority: P0
# Scheduled Date: Wed 2 Dec 2026 (Day 2)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Input upload service: save screenshots/video via core storage, persist WorkflowInput,
#   enforce limits (images ≤ 10 MB, ≤ 20; video ≤ 200 MB; PNG/JPEG/WebP; MP4/WebM); delete
#   recordings automatically after steps are extracted (keyframes kept, blurred) and log the
#   deletion.
#
# Responsibilities:
#   - Validation with ErrorCode.
#   - Deletion after analysis.
#   - Recordings stay on the client's servers (idea risk "Private data in recordings"): storage is
#     the self-hosted private volume, never a third-party service.
#
# Implementation Steps:
#   1. Implement validation.
#   2. Store via core storage (temp until D3).
#   3. Deletion hook called by analysis completion.
#   4. pytest: bad types/sizes rejected; recording removed after analysis.
#
# Required Technologies:
#   - FastAPI UploadFile
#   - core storage
#
# Expected Interfaces:
#   - save_inputs(workflow_id, form) -> WorkflowInput
#   - delete_recording(workflow_id)
#
# Dependencies:
#   - [WBS 4.3.2 depends on] 1.2.3 (local temp until then)
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - Privacy not acknowledged → VALIDATION.
#   - Supporting files ≤ 5 × 10 MB.
#
# Acceptance Criteria:
#   - [WBS 4.3.2] Rejects bad types/sizes with ErrorCode; recording file removed after analysis
#     (test).
#
# Testing Instructions:
#   - [WBS 4.3.2] pytest.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
