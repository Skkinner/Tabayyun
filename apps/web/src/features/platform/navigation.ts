/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/navigation.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 5.1.2 Cross-module wiring and end-to-end QA (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec): stageRoute, approvalRoute, stage progress
 *
 * Purpose: Central navigation map: sidebar items, DiscoveryStage → route mapping used by Continue,
 *   and approval → page routing used by the drawer and dashboard.
 *
 * Responsibilities:
 *   - stageRoute(projectId, stage) → /projects/[id]/<stage> (project.currentStage resume).
 *   - approvalRoute(request) → page that owns the approval (cleaning, integration, problem, wmw
 *     analysis/lab).
 *   - Sidebar items: Dashboard, Projects, Watch Me Work, Settings.
 *
 * Implementation Steps:
 *   1. Define route constants matching the sitemap exactly.
 *   2. Implement the two pure mapping functions.
 *   3. Unit-test every DiscoveryStage and AgentName mapping.
 *
 * Required Technologies:
 *   - TypeScript
 *
 * Expected Interfaces:
 *   - stageRoute(id, stage): string
 *   - approvalRoute(req: HumanApprovalRequest): string
 *   - SIDEBAR_ITEMS
 *
 * Dependencies:
 *   - [WBS 5.1.2 depends on] 5.1.1
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Unknown stage → /projects/[id]/interview.
 *
 * Acceptance Criteria:
 *   - [WBS 5.1.2] Demos A–C complete in EN and AR on real services; every bug has an owner.
 *
 * Testing Instructions:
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

import type { DiscoveryStage, Project } from "@/contracts/project";
import { STAGES } from "@/lib/project-repository";
import { approvalRoute, stageRoute } from "@/lib/routes";

export { approvalRoute, stageRoute };

/** Where "Continue" goes: the project's currentStage. */
export function continueRoute(project: Pick<Project, "id" | "currentStage">): string {
  return stageRoute(project.id, project.currentStage as DiscoveryStage);
}

/** Stages finished (done or skipped) out of all eight. */
export function stageProgress(project: Pick<Project, "stages">): { current: number; total: number } {
  const finished = STAGES.filter((s) => project.stages?.[s] === "done" || project.stages?.[s] === "skipped").length;
  return { current: finished, total: STAGES.length };
}

/** Projects still being worked on (not completed, not archived). */
export function isActiveProject(project: Pick<Project, "status">): boolean {
  return project.status !== "completed" && project.status !== "archived";
}
