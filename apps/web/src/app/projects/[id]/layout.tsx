/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/projects/[id]/layout.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h); 1.3.1 App
 *   shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Thu 3 Dec 2026 (Days 1–3)
 * Status: Day-1 pass-through; stepper added in 1.3.1
 *
 * Purpose: Shared layout for every /projects/[id]/* stage page: project header, 8-stage Stepper
 *   and the agent activity drawer slot. Owned by M1 so M2 and M3 stage pages render inside one
 *   consistent frame.
 *
 * Responsibilities:
 *   - Load the Project (name, currentStage, stages) via the platform projects service.
 *   - Render the Stepper with the 8 DiscoveryStage values (interview, problem, data, quality,
 *     cleaning, integration, feasibility, report) and their StageState.
 *   - Provide the drawer slot scoped to projectId.
 *   - Render children (M2 or M3 page) unchanged.
 *
 * Implementation Steps:
 *   1. Create the layout receiving params.id.
 *   2. Fetch the project with the platform hook (mock adapter until 1.2.1).
 *   3. Map stages → Stepper items: done = clickable, current, upcoming = not clickable,
 *      needs_review = amber.
 *   4. Add breadcrumbs: Projects › {project name} › {stage}.
 *   5. Mount AgentActivityDrawer with scope { projectId }.
 *   6. Handle NOT_FOUND with ErrorState.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - Default export ProjectLayout({ children, params }).
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
 *   - [WBS 1.3.1 depends on] 1.1.4
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Project archived → read-only banner.
 *   - Stage flagged needs_review after a problem edit (v2) → amber step.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *   - Stage pages from M2 and M3 render inside this layout with zero changes to their code.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *   - [WBS 1.3.1] Nav + language switch tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

// Day 1: pass-through. 1.3.1 adds the project stepper around module pages.
export default function ProjectLayout({ children }: { children: React.ReactNode }) {
  return children;
}
