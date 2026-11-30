# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/wmw/agents/analysis.py
# Module: Watch Me Work
# Owner: Member 4 — Watch Me Work · role: Watch Me Work (full stack)
# Branch: feature/watch-me-work
# WBS Task ID: 4.4.1 Workflow analysis agent: text + screenshots (P0, 5 h); 4.4.2 Video pipeline
#   and repetition detection (P0, 4 h); 4.4.4 UI element detection: OmniParser (YOLO) (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Tue 1 Dec – Sat 5 Dec 2026 (Days 1–5) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Workflow Analysis Agent: LangGraph pipeline text → screenshots → video keyframes →
#   merge → confirm, producing WorkflowSteps with evidence and certainty for any of the 7 input
#   combinations.
#
# Responsibilities:
#   - Text → Claude structured steps + clarification questions.
#   - Each screenshot → OmniParser boxes (vision/ui_detector.py) + Claude vision (application,
#     visible UI elements, likely action).
#   - Video → keyframes from services/video.py → same vision analysis with timestamps.
#   - Tool calling: the detector, OCR text reading and repetition search are exposed to the model
#     as tools through core.llm.complete_with_tools().
#   - Merge: sequence synthesis across sources with evidence refs (text span id | screenshot id |
#     "t=00:13") and certainty observed / inferred.
#   - Steps between two screenshots are inferred and require confirmation.
#   - Conflicts (text 120/day vs video 11 in 5 min) → warning.
#   - Too-thin evidence → INSUFFICIENT_DATA with clarification questions.
#   - Emit AgentEvents (agent "workflow_analysis") per node.
#
# Implementation Steps:
#   1. Define the typed graph state (inputs, partial steps per source, conflicts, questions).
#   2. Implement text node with prompt wmw/analysis.v1 (medium effort).
#   3. Implement screenshot node: detector boxes + prompt wmw/vision.v1 per image.
#   4. Implement video node calling services/video.py keyframes then vision.
#   5. Implement merge node (ordering, evidence, certainty, dedupe).
#   6. Implement repetition hook (services/repetition.py) and conflict detection.
#   7. Implement INSUFFICIENT_DATA path.
#   8. Test all 7 combinations with fixtures; eval on 10 tasks (5.4.2).
#
# Required Technologies:
#   - LangGraph
#   - Claude vision via core.llm
#   - OmniParser (YOLO)
#   - OpenCV / PySceneDetect (via services/video.py)
#
# Expected Interfaces:
#   - analyze(workflow_id: str) -> Workflow | AppError(INSUFFICIENT_DATA, details={questions})
#
# Dependencies:
#   - [WBS 4.4.1 depends on] 1.2.2 (MOCK until then)
#   - [WBS 4.4.2 depends on] 4.4.1
#   - [WBS 4.4.4 depends on] 4.4.1
#
# Independent Development Strategy: Watch Me Work is fully independent of Discovery and Data. Use
#   LLM_MODE=mock and the Demo B analysis fixtures (one per input combination C1–C7) until M1
#   releases the LLM gateway (D2). Use modules/wmw/stubs.py for storage (local temp folder), events
#   and approvals. The sandbox image is built and tested locally with Docker from Day 2; M1 adds it
#   to Compose on D3.
#
# Edge Cases:
#   - One screenshot and no text → INSUFFICIENT_DATA.
#   - Screenshots out of order → rely on user order, flag inferred.
#   - Arabic UI screenshots.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Reconstruct the employee's routine as an editable list of steps with
#     evidence.
#   - Inputs → outputs: Text, screenshots, video keyframes (any non-empty combination) →
#     WorkflowStep[] + clarification questions + conflict warnings.
#   - Prompting strategy: analysis.v1 for text; vision.v1 per image with detector boxes and user
#     annotations (4.8.1) as hints; merge prompt optional.
#   - Structured output: Pydantic step list with evidence[] and certainty; validated by the
#     gateway.
#   - Model / algorithm selection (from WBS): claude-opus-5-5 (medium effort for vision) via
#     gateway; OmniParser YOLO detector.
#   - Data preparation: Screenshots and keyframes resized to ≤ 1568 px long edge and PII regions
#     blurred before any vision call (vision/image_prep.py).
#   - Evaluation metrics: Step accuracy on 10 recorded tasks; loop detected yes/no; step accuracy
#     with vs without detector.
#   - Human approval: Inferred steps must be confirmed by the user (→ user_confirmed); conflicts
#     need confirmation.
#   - Failure and fallback: Video path slow/poor → ask for screenshots and mark video steps
#     inferred (R08); LLM failure → retry.
#   - Mock-mode behaviour: analysis.<combo>.json fixtures for C1–C7 + insufficient.
#   - LLM gateway integration: core.llm.complete_structured(images=[...]).
#   - Privacy and security: PII masked/blurred before LLM; recordings deleted after extraction.
#
# Acceptance Criteria:
#   - [WBS 4.4.1] Demo B text-only and screenshots-only produce the 6 expected steps or a
#     clarification; every step has evidence.
#   - [WBS 4.4.2] Demo B recording finds the 6-step loop and its repeat count (± 1); runs < 2 min
#     for a 5-min video.
#   - [WBS 4.4.4] Buttons and fields detected on Demo B screenshots; step accuracy compared with
#     and without detector.
#
# Testing Instructions:
#   - [WBS 4.4.1] Eval on 10 tasks (5.4.2).
#   - [WBS 4.4.2] pytest with the sample video.
#   - [WBS 4.4.4] pytest on sample screenshot.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 4 (feature/watch-me-work). Watch Me Work has no
#   dependency on Discovery or Data at any point (section 25); it must not import their internals.
#   Shared-file changes (contracts, core, components, dependencies, compose files) go to M1 as
#   integration requests; sandbox/** changes need an M1 security review.
