/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/dashboard/page.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: Show everything in progress and let the user start or resume work. This is the Next.js
 *   App Router page for /dashboard ("Main dashboard").
 *
 * Responsibilities:
 *   - Route: /dashboard (page id P02). Responsible member: M1.
 *   - Entry points: Landing CTA, sidebar. Exit / navigation: New AI Project, Watch Me Work,
 *     Continue project, workflow.
 *   - UI sections (wireframe, top to bottom): Header · breadcrumbs · drawer | Active projects |
 *     Pending reviews | Workflows | Hours saved (est.) | New AI project | Watch Me Work | Active
 *     projects with progress + Continue | Recent activity | Pending human reviews | Existing
 *     workflows.
 *   - Required components: AppShell, MetricCard ×4, ProjectList (active/completed),
 *     PendingReviews, WorkflowsTile, RecentActivity, EmptyState.
 *   - User interactions: Start project; open Watch Me Work; continue; open review; open drawer.
 *   - Data requirements — inputs: Project store, module summaries; outputs: Navigation; mock data:
 *     Seed Demo A, C projects; Demo B workflow; 12 agent events.
 *   - API endpoints: GET /api/projects → ApiResponse<Project[]> · GET /api/approvals (pending) →
 *     HumanApprovalRequest[] · GET /api/discovery/summary · GET /api/data/summary · GET
 *     /api/wmw/summary → ModuleSummary (each module exposes its own summary endpoint; dashboard
 *     fixture until Day 6) · GET (SSE) /api/events/stream → AgentEvent stream for "Recent
 *     activity"
 *   - States: loading → Skeleton (aria-busy) and, for long AI calls, progress from the SSE stream;
 *     empty → EmptyState with a single CTA; success → content with AiBadge ("AI-generated" for
 *     origin "ai", "Simulated" for origin "simulated"); error → ErrorState with Retry mapped from
 *     ErrorCode (never a stack trace).
 *   - Arabic / English: every visible string comes from next-intl messages (no hard-coded text);
 *     Arabic is a full translation, not a mirror of English; numbers use Western digits in UI
 *     except when quoting source data.
 *   - Responsive and RTL: desktop-first 1280 px; sidebar collapses to icons at 1024 px; usable at
 *     768 px and 375 px (sidebar becomes a sheet); logical CSS only so dir="rtl" needs no
 *     overrides; charts and steppers mirror; code and media controls stay LTR.
 *   - Page file stays thin: it composes feature components exported from
 *     features/platform/index.ts and does no data fetching logic itself beyond calling the feature
 *     hooks.
 *
 * Implementation Steps:
 *   1. Create the page as a server or client component as needed (interactive pages are client
 *      components) and wrap it in the shell provided by M1 (ModuleShell until AppShell lands in
 *      shared release 0.2).
 *   2. Import the feature components for this page only from features/platform/index.ts (never
 *      from another member's feature).
 *   3. Use the feature hook(s) to load data; the hook decides mock vs API from the per-module
 *      data-source switch in lib/api.ts.
 *   4. Lay out the wireframe regions in this order: Header · breadcrumbs · drawer → Active
 *      projects → Pending reviews → Workflows → Hours saved (est.) → New AI project → Watch Me Work
 *      → Active projects with progress + Continue.
 *   5. Wire the interactions: Start project; open Watch Me Work; continue; open review; open
 *      drawer. Navigation on completion: New AI Project, Watch Me Work, Continue project, workflow.
 *   6. Render loading, empty, success and error states with the shared Skeleton, EmptyState and
 *      ErrorState components; show AiBadge on every AI or simulated output.
 *   7. Add EN and AR strings to the platform message namespace; verify the page in both
 *      languages and in dark mode.
 *   8. Check 1280, 1024, 768 and 375 px widths and RTL; keyboard-only navigation with visible
 *      focus; AA contrast.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - Default export: the page component for /dashboard.
 *   - Consumes types from contracts/project.ts, contracts/agents.ts.
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *   - features/platform/index.ts (components and hooks for this page)
 *   - components/layout (ModuleShell / AppShell) and components/shared (M1)
 *   - lib/api.ts data-source switch (M1, 1.3.3)
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Unknown or deleted id in the route → NOT_FOUND ErrorState with a link back to the list page.
 *   - API unavailable or slow LLM call → keep showing the last good data, show a retry, never a
 *     blank page.
 *   - Very long Arabic text, mixed Arabic/English content and RTL numbers inside LTR code blocks.
 *   - First-time user with zero projects and zero workflows shows the EmptyState with "New AI
 *     project" and "Watch Me Work" CTAs.
 *   - A module summary endpoint fails → that tile shows "—" with tooltip, other tiles still
 *     render.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *   - [Page spec P02] Empty state for first-time user; populated state from seeds; Continue opens
 *     currentStage; pending reviews link to the approval page.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *   - Render test in EN and AR (dir="rtl") with mock data; loading, empty and error states;
 *     navigation targets.
 *
 * Integration Notes: On Day 6 the module flips from mock to API by config only. The page is linked
 *   from the sidebar / stepper (navigation owned by M1 in features/platform/navigation.ts).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { FolderPlus, Workflow } from "lucide-react";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { EmptyState } from "@/components/shared/EmptyState";
import { ErrorState } from "@/components/shared/ErrorState";
import { Button } from "@/components/ui/button";
import { errorStateProps } from "@/lib/api";
import { cn } from "@/lib/utils";
import {
  DashboardMetrics,
  PendingReviews,
  ProjectList,
  RecentActivity,
  WorkflowsTile,
  isActiveProject,
  useModuleSummaries,
  usePendingApprovals,
  useProjects,
  useRecentActivity,
} from "@/features/platform";

/** One dashboard grid cell; cells fade in one after another (40 ms apart). */
function Tile({ index, className, children }: { index: number; className?: string; children: React.ReactNode }) {
  return (
    <div
      className={cn("col-span-12 min-w-0 duration-500 animate-in fade-in fill-mode-both slide-in-from-bottom-2", className)}
      style={{ animationDelay: `${index * 40}ms` }}
    >
      {children}
    </div>
  );
}

export default function DashboardPage() {
  const t = useTranslations("platform");
  const projects = useProjects();
  const approvals = usePendingApprovals();
  const summaries = useModuleSummaries();
  const activity = useRecentActivity();

  const wmw = summaries.modules.wmw;
  const firstTime =
    projects.status === "success" &&
    (projects.data ?? []).length === 0 &&
    wmw.status !== "loading" &&
    (wmw.data?.active ?? 0) === 0;

  const actions = (
    <>
      <Button asChild>
        <Link href="/projects/new">
          <FolderPlus aria-hidden />
          {t("dashboard.newProject")}
        </Link>
      </Button>
      <Button asChild variant="secondary">
        <Link href="/automations/new">
          <Workflow aria-hidden />
          {t("dashboard.watchMeWork")}
        </Link>
      </Button>
    </>
  );

  return (
    <ModuleShell title={t("nav.dashboard")} description={t("dashboard.description")} actions={actions}>
      {firstTime ? (
        <EmptyState
          title={t("dashboard.empty.title")}
          description={t("dashboard.empty.description")}
          action={<div className="flex flex-wrap justify-center gap-2">{actions}</div>}
        />
      ) : (
        <div className="flex flex-col gap-6">
          {projects.error && projects.data && (
            <ErrorState {...errorStateProps(projects.error, projects.reload)} retrying={projects.refreshing} />
          )}

          <DashboardMetrics
            activeProjects={{
              loading: projects.status === "loading",
              unavailable: projects.status === "error",
              value: projects.data?.filter(isActiveProject).length,
              origin: projects.origin,
            }}
            pendingReviews={{
              loading: approvals.status === "loading",
              unavailable: approvals.status === "error",
              value: approvals.data?.length,
              origin: approvals.origin,
            }}
            workflows={{
              loading: wmw.status === "loading",
              unavailable: wmw.status === "error",
              value: wmw.data?.active,
              origin: wmw.origin,
            }}
            hoursSaved={{
              loading: summaries.hoursSaved.status === "loading",
              unavailable: summaries.hoursSaved.status === "error",
              value: summaries.hoursSaved.data,
              origin: summaries.hoursSaved.origin,
            }}
          />

          {/* DOM order = reading and tab order (Projects, Activity, Reviews, Workflows). From 1024 px the
              activity column spans both rows; the second row is 1fr so it absorbs the activity height. */}
          <div className="grid grid-cols-12 items-start gap-6 laptop:grid-rows-[auto_1fr]">
            <Tile index={4} className="laptop:col-span-8">
              <ProjectList
                projects={projects.data}
                loading={projects.status === "loading"}
                error={projects.error}
                onRetry={projects.reload}
                origin={projects.origin}
              />
            </Tile>
            <Tile index={5} className="laptop:col-span-4 laptop:row-span-2">
              <RecentActivity events={activity.events} status={activity.status} />
            </Tile>
            <Tile index={6} className="tablet:col-span-6 laptop:col-span-4">
              <PendingReviews
                approvals={approvals.data}
                loading={approvals.status === "loading"}
                error={approvals.error}
                onRetry={approvals.reload}
                origin={approvals.origin}
              />
            </Tile>
            <Tile index={7} className="tablet:col-span-6 laptop:col-span-4">
              <WorkflowsTile
                summary={wmw.data}
                loading={wmw.status === "loading"}
                unavailable={wmw.status === "error"}
                origin={wmw.origin}
              />
            </Tile>
          </div>
        </div>
      )}
    </ModuleShell>
  );
}
