# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/ml/baselines.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon (P0, 5 h)
# Priority: P0
# Scheduled Date: Fri 4 Dec – Sat 5 Dec 2026 (Days 4–5) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Baseline models: naive seasonal, linear regression, HistGradientBoosting and XGBoost on
#   the same time split; returns measured ModelEvaluation[].
#
# Responsibilities:
#   - Train each model, evaluate MAE/MAPE, compute deltaVsNaive.
#   - Reproducible with fixed seed.
#   - Hyperparameter tuning and model selection (bootcamp lesson 5-4): small search with
#     time-series cross-validation on the training period only; the holdout is never used for
#     tuning.
#   - Classification/regression/tree baselines (lessons 4-2 to 4-5) when the suggested AiTask is
#     classification rather than forecasting.
#
# Implementation Steps:
#   1. Implement naive seasonal first (the bar to beat).
#   2. Add linear regression, HistGradientBoosting, XGBoost.
#   3. Return ModelEvaluation[] with measured values.
#   4. pytest on fixture CSV.
#
# Required Technologies:
#   - scikit-learn
#   - XGBoost
#
# Expected Interfaces:
#   - run_baselines(df) -> list[ModelEvaluation]
#
# Dependencies:
#   - [WBS 2.5.2 depends on] Cleaned dataset (fixture CSV until integration)
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Constant series → all models equal naive; report honestly.
#
# AI / ML Design Notes:
#   - Model / algorithm selection (from WBS): naive seasonal, linear regression,
#     HistGradientBoosting, XGBoost.
#   - Data preparation: Cleaned Demo A ER visits (fixture CSV until integration); features: date,
#     Hijri day of Dhu al-Hijjah, Ramadan flag, hospital, region, lags.
#   - Evaluation metrics: MAE and MAPE on a time-ordered holdout vs naive seasonal.
#   - Human approval: Results shown on /feasibility; user sees measured numbers.
#   - Failure and fallback: Model fails to train → excluded with a logged reason; naive baseline
#     always present.
#   - Mock-mode behaviour: Feasibility fixtures until real metrics exist.
#   - Privacy and security: Aggregated counts only; no personal data.
#   - Pipeline (preprocess → train → evaluate → validate → compare): preprocess (features.py) →
#     split (split.py) → train → evaluate (evaluation.py) → compare to naive.
#
# Acceptance Criteria:
#   - [WBS 2.5.2] No leakage (split by time); results reproducible with fixed seed; numbers shown
#     are measured, not illustrative.
#
# Testing Instructions:
#   - [WBS 2.5.2] pytest on fixture CSV.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
