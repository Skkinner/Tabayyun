/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/contracts/watch-me-work.ts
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
 *     InputMode (text, screenshots, video); Screenshot { id, fileName, mimeType png|jpeg|webp,
 *     sizeBytes, order, objectUrl?, description?, annotations? }; WorkflowInput (any non-empty
 *     combination of modes; privacyAcknowledged; text?; screenshots?; overallDescription?; video?:
 *     mp4|webm with durationSec; supportingFiles?; frequencyPerDay?; manualSecondsPerRun?);
 *     WorkflowEvidence { source, ref (text span id | screenshot id | "t=00:13"), startSec?,
 *     endSec?, excerpt? }; WorkflowStep { id, order, description, application, input?, output?,
 *     evidence[], confidence, certainty: observed|inferred|user_confirmed, repeated,
 *     repetitionGroup?, estimatedSeconds?, editedByUser? }; Workflow { id, name, category,
 *     applications[], frequency { perDay, workingDaysPerWeek }, steps[], status (draft … rejected
 *     incl. needs_info), createdAt, updatedAt, demo?: 'B' }; AutomationOpportunity { …,
 *     reductionPct, weeklyManualHours, weeklySavingsHours, isEstimate: true }; AutomationScript {
 *     id, opportunityId, language: python, code, libraries[], entryPoint, inputs[], outputs[],
 *     version }; AutomationTestResult { id, scriptId, status queued|running|passed|failed,
 *     simulated: boolean (false for real sandbox runs, true only in mock mode — decision Q03),
 *     logs[], error?, manualDurationSec, automatedDurationSec, rowsCompared, mismatches }.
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

import type { Confidence, ID, ISODate } from "./common";

export type InputMode = "text" | "screenshots" | "video";
export interface Screenshot {
  id: ID;
  fileName: string;
  mimeType: "image/png" | "image/jpeg" | "image/webp";
  sizeBytes: number;
  order: number;
  objectUrl?: string;
  description?: string;
  annotations?: { x: number; y: number; w: number; h: number; note: string }[];
}
export interface WorkflowInput {
  // any non-empty combination of modes is valid
  workflowId: ID;
  modes: InputMode[];
  privacyAcknowledged: boolean;
  text?: { description: string; tools: string[]; inputs?: string; expectedOutput?: string };
  screenshots?: Screenshot[];
  overallDescription?: string;
  video?: {
    fileName: string;
    mimeType: "video/mp4" | "video/webm";
    sizeBytes: number;
    durationSec: number;
    objectUrl?: string;
  };
  supportingFiles?: { name: string; sizeBytes: number; kind: string }[];
  frequencyPerDay?: number;
  manualSecondsPerRun?: number;
}
export interface WorkflowEvidence {
  source: InputMode;
  ref: string; // text span id | screenshot id | "t=00:13"
  startSec?: number;
  endSec?: number;
  excerpt?: string;
}
export interface WorkflowStep {
  id: ID;
  order: number;
  description: string;
  application: string;
  input?: string;
  output?: string;
  evidence: WorkflowEvidence[];
  confidence: Confidence;
  certainty: "observed" | "inferred" | "user_confirmed";
  repeated: boolean;
  repetitionGroup?: string;
  estimatedSeconds?: number;
  editedByUser?: boolean;
}
export interface Workflow {
  id: ID;
  name: string;
  category: "data_entry" | "reporting" | "consolidation" | "form_filling" | "file_management" | "other";
  applications: string[];
  frequency: { perDay: number; workingDaysPerWeek: number };
  steps: WorkflowStep[];
  status:
    | "draft"
    | "input_ready"
    | "analyzing"
    | "analyzed"
    | "needs_info"
    | "automation_proposed"
    | "testing"
    | "approved"
    | "not_feasible"
    | "rejected";
  createdAt: ISODate;
  updatedAt: ISODate;
  demo?: "B";
}
export interface AutomationOpportunity {
  id: ID;
  workflowId: ID;
  title: string;
  stepIds: ID[];
  feasibility: "high" | "medium" | "low" | "not_feasible";
  secondsPerTransaction: number;
  transactionsPerDay: number;
  workingDaysPerWeek: number;
  reductionPct: number;
  weeklyManualHours: number;
  weeklySavingsHours: number;
  technology: string[];
  requiredInputs: string[];
  expectedOutputs: string[];
  risks: string[];
  isEstimate: true;
}
export interface AutomationScript {
  id: ID;
  opportunityId: ID;
  language: "python";
  code: string;
  libraries: string[];
  entryPoint: string;
  inputs: string[];
  outputs: string[];
  version: number;
}
export interface AutomationTestResult {
  id: ID;
  scriptId: ID;
  status: "queued" | "running" | "passed" | "failed";
  simulated: boolean; // Q03: false for real sandbox runs
  logs: { at: ISODate; level: "info" | "warn" | "error"; message: string }[];
  error?: string;
  manualDurationSec: number;
  automatedDurationSec: number;
  rowsCompared: number;
  mismatches: number;
}
