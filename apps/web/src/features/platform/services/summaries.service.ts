/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/services/summaries.service.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h); 5.1.2 Cross-module
 *   wiring and end-to-end QA (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec – Sun 6 Dec 2026 (Days 5–6)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec): mock seed or GET /api/<module>/summary per module switch; Day-6 wiring (5.1.2) only flips config
 *
 * Purpose: summaries.service: Module summaries service: mock dashboard fixture until Day 6, then
 *   GET /api/<module>/summary.
 *
 * Responsibilities:
 *   - Module summaries service: mock dashboard fixture until Day 6, then GET
 *     /api/<module>/summary.
 *   - Return ApiResponse<T> envelopes in both mock and API mode so callers handle one shape.
 *   - Mock results carry origin "simulated".
 *
 * Implementation Steps:
 *   1. Define the service interface (one method per endpoint the feature uses).
 *   2. Implement it for this mode.
 *   3. Load fixtures from ../mocks (mock) or call lib/api.ts (API).
 *   4. Test that mock and API shapes are identical.
 *
 * Required Technologies:
 *   - TypeScript
 *   - lib/api.ts
 *
 * Expected Interfaces:
 *   - Named exports for the service interface/implementation (see Responsibilities).
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *   - [WBS 5.1.2 depends on] 5.1.1
 *   - lib/api.ts (M1)
 *   - contracts/project.ts, contracts/agents.ts
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Fixture missing for a scenario → return ApiError NOT_FOUND, never throw.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *   - [WBS 5.1.2] Demos A–C complete in EN and AR on real services; every bug has an owner.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *   - [WBS 5.1.2] Playwright smoke or manual script.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import type { ModuleSummary, HumanApprovalRequest } from "@/contracts/agents";
import type { ApiResponse } from "@/contracts/common";
import seed from "@/features/platform/mocks/dashboard.seed.json";
import { apiFetch, dataSource } from "@/lib/api";

export type SummaryModule = ModuleSummary["module"];
export const SUMMARY_MODULES: readonly SummaryModule[] = ["discovery", "data", "wmw"];

const seededSummaries = seed.summaries as ModuleSummary[];
const seededApprovals = seed.approvals as HumanApprovalRequest[];

function simulated<T>(data: T, label: string): ApiResponse<T> {
  return { ok: true, data: JSON.parse(JSON.stringify(data)) as T, origin: "simulated", requestId: `mock-${label}` };
}

function missing(what: string): ApiResponse<never> {
  return {
    ok: false,
    error: { code: "NOT_FOUND", message: `No fixture for ${what}.`, details: { retryable: false } },
    requestId: `mock-${what}`,
  };
}

/**
 * One module's dashboard summary. Each module has its own switch (NEXT_PUBLIC_DATA_SOURCE_<MODULE>),
 * so a module whose /summary endpoint is not live yet keeps its seed while the others are real.
 */
export async function getModuleSummary(module: SummaryModule): Promise<ApiResponse<ModuleSummary>> {
  if (dataSource(module) === "api") return apiFetch<ModuleSummary>(`/api/${module}/summary`);
  const found = seededSummaries.find((s) => s.module === module);
  return found ? simulated(found, `summary-${module}`) : missing(`summary-${module}`);
}

/** Pending human reviews across modules (GET /api/approvals?status=pending). */
export async function getPendingApprovals(): Promise<ApiResponse<HumanApprovalRequest[]>> {
  if (dataSource("platform") === "api") {
    return apiFetch<HumanApprovalRequest[]>("/api/approvals", { query: { status: "pending" } });
  }
  return simulated(seededApprovals.filter((a) => a.status === "pending"), "approvals");
}

/**
 * Estimated hours saved per month by Watch Me Work. There is no live source until the wmw module
 * exposes one, so API mode returns null (shown as "—"): no invented numbers.
 */
export async function getHoursSaved(): Promise<ApiResponse<number | null>> {
  if (dataSource("wmw") === "api") return { ok: true, data: null, origin: "computed", requestId: "" };
  return simulated(seed.hoursSavedPerMonth, "hours-saved");
}

/** Seeded agent events for MOCK mode (12 across the agents), newest first. */
export const seededEvents = seed.events;
