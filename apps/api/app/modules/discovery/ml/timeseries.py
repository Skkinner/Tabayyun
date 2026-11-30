# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/ml/timeseries.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.5.4 Time-series models: LSTM (Keras) and Prophet (P0, 3.5 h)
# Priority: P0
# Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Time-series models: Keras LSTM on daily ER visits per hospital (windowed sequences,
#   early stopping) and Prophet with Hajj and Ramadan holiday regressors; same holdout and metrics.
#
# Responsibilities:
#   - LSTM: windowing, scaling fit on train only, early stopping, fixed seeds.
#   - Prophet: holidays for Hajj and Ramadan.
#   - Best model chosen by MAE alongside the baselines.
#
# Implementation Steps:
#   1. Implement windowing helper.
#   2. Train/evaluate LSTM.
#   3. Train/evaluate Prophet with regressors.
#   4. Return ModelEvaluation entries.
#   5. pytest on fixture series.
#
# Required Technologies:
#   - TensorFlow / Keras (LSTM)
#   - Prophet
#
# Expected Interfaces:
#   - run_lstm(series) -> ModelEvaluation
#   - run_prophet(series) -> ModelEvaluation
#
# Dependencies:
#   - [WBS 2.5.4 depends on] 2.5.2
#
# Independent Development Strategy: Work in MOCK mode from Day 1: LLM_MODE=mock and the discovery
#   fixtures (apps/api/app/modules/discovery/fixtures/) feed both backend and frontend. Use
#   modules/discovery/stubs.py for core.llm.complete_structured(), core.events.emit() and approvals
#   until M1 releases them (D2/D3) — same function names and signatures, so switching is an import
#   change only. Train and test on apps/api/data/demo_a clean fixture until
#   data.public.get_clean_dataset() is wired on Day 6.
#
# Edge Cases:
#   - Too few points for windows → skip with note.
#
# AI / ML Design Notes:
#   - Model / algorithm selection (from WBS): LSTM (Keras) and Prophet (bootcamp lessons 8-3/8-4).
#   - Data preparation: Cleaned Demo A ER visits (fixture CSV until integration); features: date,
#     Hijri day of Dhu al-Hijjah, Ramadan flag, hospital, region, lags.
#   - Evaluation metrics: MAE and MAPE on a time-ordered holdout vs naive seasonal.
#   - Human approval: Results shown on /feasibility; user sees measured numbers.
#   - Failure and fallback: Model fails to train → excluded with a logged reason; naive baseline
#     always present.
#   - Mock-mode behaviour: Feasibility fixtures until real metrics exist.
#   - Privacy and security: Aggregated counts only; no personal data.
#
# Acceptance Criteria:
#   - [WBS 2.5.4] Both models evaluated on the same time split; results appear in the comparison
#     chart; seeds fixed.
#
# Testing Instructions:
#   - [WBS 2.5.4] pytest on fixture series.
#
# Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
#
# Ownership Boundary: Owned exclusively by Member 2 (feature/ai-discovery). It must not import
#   internals of modules/data, modules/wmw or features/data-intelligence, features/watch-me-work;
#   cross-module data is read only through data.public (backend) or the other feature's index.ts
#   (frontend). Changes needed in shared files (contracts, core, components, lib, package.json,
#   pyproject.toml) are requested from M1 as integration requests.
