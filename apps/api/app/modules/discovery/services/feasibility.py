# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/services/feasibility.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.5.1 Feasibility checks (backend) (P0, 3 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec 2026 (Day 3)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Feasibility Agent service: deterministic readiness checks on the cleaned dataset plus
#   Claude judgment for business fit and rule alternative → FeasibilityResult (go / no_go /
#   needs_more_data).
#
# Responsibilities:
#   - Deterministic checks: row count, date span, seasons covered, target column present, missing
#     %.
#   - Criteria keys: data_available, target_defined, history_sufficient, features_relevant,
#     business_fit, rule_alternative — each with status and note.
#   - Call ml/ for measured ModelEvaluation[] when data permits.
#   - LLM judgment via prompts/feasibility.v1.md.
#   - Decision rules: missing target → needs_more_data; rule wins → no_go with ruleAlternative.
#
# Implementation Steps:
#   1. Load data via data.public.get_clean_dataset(project_id) (fixture CSV until Day 6).
#   2. Implement each deterministic check.
#   3. Run baselines/time-series when go-candidate.
#   4. Ask the LLM for business fit + rule alternative.
#   5. Combine into FeasibilityResult; emit events.
#   6. pytest per decision path (go, no_go, needs_more_data).
#
# Required Technologies:
#   - pandas
#   - Claude via core.llm
#   - ml/ services
#
# Expected Interfaces:
#   - assess(project_id: str) -> FeasibilityResult
#
# Dependencies:
#   - [WBS 2.5.1 depends on] Data summary fixture (real data at integration)
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Demo C: 4 months history (~380 permits), no "delayed" target → no_go or needs_more_data.
#   - Too little history (< one season) → needs_more_data.
#
# AI / ML Design Notes:
#   - Agent / model purpose: Decide honestly whether AI helps; No-Go is valid (objective O3).
#   - Inputs → outputs: Problem + data summary + model results → FeasibilityResult.
#   - Prompting strategy: feasibility.v1 prompt: judge only from given checks/metrics.
#   - Structured output: Pydantic model for criteria notes + ruleAlternative.
#   - Model / algorithm selection (from WBS): Deterministic checks + claude-opus-5-5 (low/medium
#     effort); models from ml/.
#   - Data preparation: Uses cleaned dataset from Data module.
#   - Evaluation metrics: Go/No-Go accuracy on 10 mixed cases (5.2.5).
#   - Human approval: User reviews before report generation.
#   - Failure and fallback: LLM failure → deterministic decision with "business fit not assessed"
#     note.
#   - Mock-mode behaviour: feasibility.go / no_go / needs_more_data fixtures.
#   - LLM gateway integration: core.llm.complete_structured().
#   - Privacy and security: Send only summaries/metrics to the LLM, never rows.
#
# Acceptance Criteria:
#   - [WBS 2.5.1] Demo C returns no_go or needs_more_data; missing target returns needs_more_data;
#     every criterion has a note.
#
# Testing Instructions:
#   - [WBS 2.5.1] pytest per decision path.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
