# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/data/services/matching.py
# Module: Data Intelligence
# Owner: Member 3 — Data Intelligence · role: Data Intelligence (full stack)
# Branch: feature/data-intelligence
# WBS Task ID: 3.5.1 Matching service: RapidFuzz + Splink (P0, 3 h)
# Priority: P0
# Scheduled Date: Sat 5 Dec 2026 (Day 5)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Matching Agent: RapidFuzz + Splink matching and integration → IntegrationResult.
#
# Responsibilities:
#   - Normalize names with the rules library (CAMeL).
#   - RapidFuzz token-set ratio + code match for small reference lists.
#   - Splink probabilistic record linkage for larger tables.
#   - Confidence bands: ≥ 0.9 auto, 0.7–0.9 review (approval request), < 0.7 unmatched.
#   - Merged preview and counts; skip support.
#   - Output (idea file): one joined dataset with a match-confidence column (plus match method),
#     exported with the cleaned data.
#
# Implementation Steps:
#   1. Implement normalization keys.
#   2. RapidFuzz path.
#   3. Splink path (worker if heavy).
#   4. Bands and approval requests.
#   5. pytest with labeled pairs; Splink and RapidFuzz agree on Demo A.
#
# Required Technologies:
#   - RapidFuzz
#   - Splink
#   - CAMeL Tools
#
# Expected Interfaces:
#   - integrate(project_id, left_id, right_id, keys) -> IntegrationResult
#
# Dependencies:
#   - [WBS 3.5.1 depends on] 3.2.1
#
# Independent Development Strategy: The rules library and profiling are pure Python and testable
#   from Day 1 with no other member. Use modules/data/stubs.py for core.storage (temp folder),
#   core.events.emit() and approvals until M1 releases them (D3). Use a local mock project instead
#   of the approved ProblemStatement from Discovery. The frontend reads
#   features/data-intelligence/mocks until the API is live (per-module data-source switch in
#   lib/api.ts).
#
# Edge Cases:
#   - No candidate at all → unmatched.
#   - Two candidates with equal score → review.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Deterministic Python — no LLM is used in profiling, cleaning or
#     matching (section 13.3), which keeps results testable.
#   - Evaluation metrics: Match F1 in the benchmark.
#   - Human approval: 0.7–0.9 matches require a human decision.
#
# Acceptance Criteria:
#   - [WBS 3.5.1] Demo A hospital names match the directory; uncertain matches create approval
#     requests.
#
# Testing Instructions:
#   - [WBS 3.5.1] pytest with labeled pairs.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 3 (feature/data-intelligence). It must not
#   import internals of modules/discovery or modules/wmw; other modules consume data results only
#   through modules/data/public.py and features/data-intelligence/index.ts. Shared-file changes
#   (contracts, core, components, dependencies) go to M1 as integration requests.
