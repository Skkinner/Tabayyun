# TALI'A (طليعة) — REPOSITORY SKELETON PLACEHOLDER. NOT IMPLEMENTED.
# This file intentionally contains no executable code. It is the implementation
# brief for its owner, derived from talia-full-stack-plan-wbs.html (single source of truth).
#
# File: apps/api/app/modules/discovery/ml/features.py
# Module: AI Discovery & Feasibility
# Owner: Member 2 — AI Discovery & Feasibility · role: AI Discovery & Feasibility (full stack)
# Branch: feature/ai-discovery
# WBS Task ID: 2.5.2 Baseline models: scikit-learn, XGBoost, AutoGluon (P0, 5 h)
# Priority: P0
# Scheduled Date: Fri 4 Dec – Sat 5 Dec 2026 (Days 4–5) · includes Friday 4 Dec half day (~4 h at
#   own time, no meetings)
# Status: Not started — PLACEHOLDER, NOT IMPLEMENTED (contains documentation only)
#
# Purpose: Feature engineering for ER-visit forecasting: calendar features (Gregorian date, Hijri
#   day of Dhu al-Hijjah, Ramadan flag), hospital, region, lag features — computed without leakage.
#
# Responsibilities:
#   - Build features per (hospital, date/shift).
#   - Lags computed only from past values.
#   - Automatic preprocessing (bootcamp lesson 5-1): categorical encoding, scaling fitted on train
#     only, date features.
#   - Hijri conversions via hijridate (same as Data rules).
#
# Implementation Steps:
#   1. Define feature builder.
#   2. Unit-test no future information is used.
#
# Required Technologies:
#   - pandas
#   - hijridate
#
# Expected Interfaces:
#   - build_features(df) -> DataFrame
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
#   - Missing days/hospitals → explicit gaps, not zeros.
#
# AI / ML Design Notes:
#   - Data preparation: Cleaned Demo A ER visits (fixture CSV until integration); features: date,
#     Hijri day of Dhu al-Hijjah, Ramadan flag, hospital, region, lags.
#   - Evaluation metrics: MAE and MAPE on a time-ordered holdout vs naive seasonal.
#   - Human approval: Results shown on /feasibility; user sees measured numbers.
#   - Failure and fallback: Model fails to train → excluded with a logged reason; naive baseline
#     always present.
#   - Mock-mode behaviour: Feasibility fixtures until real metrics exist.
#   - Privacy and security: Aggregated counts only; no personal data.
#   - Pipeline (preprocess → train → evaluate → validate → compare): Feature step of preprocess →
#     train → evaluate.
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
