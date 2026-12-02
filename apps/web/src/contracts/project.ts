/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/contracts/project.ts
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
 *     ProjectStatus (draft, interviewing, problem_approved, data_preparation, feasibility,
 *     reporting, completed, archived); DiscoveryStage (interview, problem, data, quality,
 *     cleaning, integration, feasibility, report); StageState (not_started, in_progress,
 *     needs_review, done, skipped); Project { id, name, organization, industry, initialProblem,
 *     desiredOutcome, notes?, status, currentStage, stages: Record<DiscoveryStage, StageState>,
 *     createdAt, updatedAt, demo?: 'A'|'C' }; NewProjectInput = Pick<Project,
 *     name|organization|industry|initialProblem|desiredOutcome|notes>; ProjectRepository { list,
 *     get, create, update, archive, remove } (M2/M3 use an in-memory adapter until M1's store
 *     lands).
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

import type { ID, ISODate } from "./common";

export type ProjectStatus =
  | "draft"
  | "interviewing"
  | "problem_approved"
  | "data_preparation"
  | "feasibility"
  | "reporting"
  | "completed"
  | "archived";
export type DiscoveryStage =
  | "interview"
  | "problem"
  | "data"
  | "quality"
  | "cleaning"
  | "integration"
  | "feasibility"
  | "report";
export type StageState = "not_started" | "in_progress" | "needs_review" | "done" | "skipped";
export interface Project {
  id: ID;
  name: string;
  organization: string;
  industry: string;
  initialProblem: string;
  desiredOutcome: string;
  notes?: string;
  status: ProjectStatus;
  currentStage: DiscoveryStage;
  stages: Record<DiscoveryStage, StageState>;
  createdAt: ISODate;
  updatedAt: ISODate;
  demo?: "A" | "C";
}
export type NewProjectInput = Pick<
  Project,
  "name" | "organization" | "industry" | "initialProblem" | "desiredOutcome" | "notes"
>;
export interface ProjectRepository {
  // M2/M3 use an in-memory adapter until M1's store lands
  list(): Promise<Project[]>;
  get(id: ID): Promise<Project | undefined>;
  create(input: NewProjectInput): Promise<Project>;
  update(id: ID, patch: Partial<Project>): Promise<Project>;
  archive(id: ID): Promise<void>;
  remove(id: ID): Promise<void>;
}
