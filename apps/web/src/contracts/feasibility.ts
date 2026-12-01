/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/contracts/feasibility.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.3 Contracts v1: TypeScript + Pydantic (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.3 Contracts v1 (Day 1)
 *
 * Purpose: Shared TypeScript contract file (Contracts v1, frozen Tue 1 Dec 13:00). The TS file is
 *   the specification; Pydantic models mirror it 1:1 with camelCase on the wire.
 *
 * Responsibilities:
 *   - Declare exactly these types from plan section 16 (transcribe verbatim; do not rename):
 *     ModelEvaluation { model:
 *     naive_seasonal|rule_based|linear_regression|gradient_boosting|xgboost|autogluon|lstm|prophet;
 *     label; metric: MAE|MAPE|F1; value; deltaVsNaive?; illustrative: boolean } (the four extra
 *     models and boolean illustrative added at kickoff, decision Q02); FeasibilityResult {
 *     projectId, decision: go|no_go|needs_more_data, criteria: { key:
 *     data_available|target_defined|history_sufficient|features_relevant|business_fit|rule_alternative;
 *     status: pass|warn|fail; note }[], suggestedTask, recommendedBaseline, ruleAlternative,
 *     evaluations, limitations[], nextSteps[], origin }; DiagnosticReport { id, projectId, locale,
 *     status: draft|approved, generatedAt, approvedAt?, origin, sections: { key:
 *     executive_summary|problem|context|quality|cleaning|integration|feasibility|evaluation|risks|next_steps|evidence;
 *     title; body; evidenceRefs[] }[] }.
 *   - Only types — no runtime code, no functions.
 *   - After the freeze only additive changes are allowed (new optional field or enum value),
 *     proposed in a PR labelled "contracts" and merged by M1 after affected owners approve.
 *
 * Implementation Steps:
 *   1. Copy the interfaces from section 16 of the plan into this file exactly.
 *   2. Export every type as a named export; re-export from contracts/index.ts.
 *   3. Run tsc --noEmit (strict).
 *   4. Get review from M2–M4 before 13:00 Day 1; tag the commit "contracts-v1".
 *   5. Pair with apps/api schemas: each module owner writes the Pydantic model and a test that
 *      validates the shared JSON fixture against both sides.
 *
 * Required Technologies:
 *   - TypeScript strict
 *
 * Expected Interfaces:
 *   - Named type exports only (see Responsibilities).
 *
 * Dependencies:
 *   - [WBS 1.1.3 depends on] 1.1.2
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Kickoff decisions Q01–Q03 are already reflected in the type list above (DataOrigin "ai";
 *     ModelEvaluation extra models + boolean illustrative; AutomationTestResult.simulated
 *     boolean). Keep TS and Pydantic identical.
 *   - Enum drift between TS and Python is caught by the shared-fixture serialization test.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.3] All types compile (tsc, mypy-lite via ruff); reviewed by M2–M4; frozen 13:00,
 *     additive changes only after.
 *
 * Testing Instructions:
 *   - [WBS 1.1.3] tsc + pytest import test.
 *
 * Integration Notes: Imported by every feature (read-only). Contract changes follow
 *   docs/api-contracts.md "Change process".
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import type { DataOrigin, ID, ISODate, Locale } from "./common";
import type { AiTask } from "./discovery";

export interface ModelEvaluation {
  model:
    | "naive_seasonal"
    | "rule_based"
    | "linear_regression"
    | "gradient_boosting"
    | "xgboost"
    | "autogluon"
    | "lstm"
    | "prophet"; // extra models: Q02
  label: string;
  metric: "MAE" | "MAPE" | "F1";
  value: number;
  deltaVsNaive?: number;
  illustrative: boolean; // Q02: false for measured results
}
export interface FeasibilityResult {
  projectId: ID;
  decision: "go" | "no_go" | "needs_more_data";
  criteria: {
    key:
      | "data_available"
      | "target_defined"
      | "history_sufficient"
      | "features_relevant"
      | "business_fit"
      | "rule_alternative";
    status: "pass" | "warn" | "fail";
    note: string;
  }[];
  suggestedTask: AiTask;
  recommendedBaseline: string;
  ruleAlternative: string;
  evaluations: ModelEvaluation[];
  limitations: string[];
  nextSteps: string[];
  origin: DataOrigin;
}
export interface DiagnosticReport {
  id: ID;
  projectId: ID;
  locale: Locale;
  status: "draft" | "approved";
  generatedAt: ISODate;
  approvedAt?: ISODate;
  origin: DataOrigin;
  sections: {
    key:
      | "executive_summary"
      | "problem"
      | "context"
      | "quality"
      | "cleaning"
      | "integration"
      | "feasibility"
      | "evaluation"
      | "risks"
      | "next_steps"
      | "evidence";
    title: string;
    body: string;
    evidenceRefs: string[];
  }[];
}
