/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/projects/page.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: Find, resume and manage AI projects. This is the Next.js App Router page for /projects
 *   ("Project management").
 *
 * Responsibilities:
 *   - Route: /projects (page id P03). Responsible member: M1.
 *   - Entry points: Sidebar, dashboard. Exit / navigation: Continue → stage route; New Project →
 *     /projects/new.
 *   - UI sections (wireframe, top to bottom): Header · New project | Search | Status ▾ | Stage ▾ |
 *     Table | Cards | Projects table: name · org · status · stage · created · updated · actions.
 *   - Required components: Search, Filters (status, stage), ViewToggle, DataTable / ProjectCard,
 *     RowActions, ConfirmDialog.
 *   - User interactions: Search, filter, toggle view, continue, rename, archive, delete (confirm).
 *   - Data requirements — inputs: Project store; outputs: Updated projects; mock data: 6 projects
 *     across statuses.
 *   - API endpoints: GET /api/projects → Project[] · PATCH /api/projects/{id} (rename, archive) →
 *     Project · DELETE /api/projects/{id} → deletes project and its files (cascade)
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
 *   4. Lay out the wireframe regions in this order: Header · New project → Search → Status ▾ →
 *      Stage ▾ → Table | Cards → Projects table: name · org · status · stage · created · updated ·
 *      actions.
 *   5. Wire the interactions: Search, filter, toggle view, continue, rename, archive, delete
 *      (confirm). Navigation on completion: Continue → stage route; New Project → /projects/new.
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
 *   - Default export: the page component for /projects.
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
 *   - Delete requires ConfirmDialog (focus on Cancel by default).
 *   - Archived projects hidden by default with a toggle; filters combine (status AND stage AND
 *     search).
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *   - [Page spec P03] All actions persist; filters combine; delete confirms; archived hidden by
 *     default with toggle.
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
import { useCallback, useEffect, useMemo, useState } from "react";
import { Plus } from "lucide-react";
import { toast } from "sonner";
import type { ApiError, ApiResponse } from "@/contracts/common";
import type { Project } from "@/contracts/project";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { AiBadge } from "@/components/shared/AiBadge";
import { EmptyState } from "@/components/shared/EmptyState";
import { ErrorState } from "@/components/shared/ErrorState";
import { Skeleton } from "@/components/shared/Skeleton";
import { Button } from "@/components/ui/button";
import { errorStateProps } from "@/lib/api";
import {
  type ProjectActionKind,
  type ProjectFilters,
  ProjectCard,
  ProjectsTable,
  ProjectsToolbar,
  type ProjectsView,
  defaultProjectFilters,
  filterProjects,
  useProjects,
  usePreferencesStore,
} from "@/features/platform";

const feedbackKey: Record<ProjectActionKind, string> = {
  rename: "renamed",
  archive: "archived",
  restore: "restored",
  delete: "deleted",
};

export default function ProjectsPage() {
  const t = useTranslations("platform");
  // Archived projects are loaded too so the "Show archived" toggle is instant; hidden by default.
  const projects = useProjects({ includeArchived: true });
  const [filters, setFilters] = useState<ProjectFilters>(defaultProjectFilters);
  // The last view chosen is remembered (preferences store, localStorage).
  const savedView = usePreferencesStore((s) => s.projectsView);
  const setProjectsView = usePreferencesStore((s) => s.setProjectsView);
  const [view, setViewState] = useState<ProjectsView>("table");
  const setView = useCallback(
    (next: ProjectsView) => {
      setViewState(next);
      setProjectsView(next);
    },
    [setProjectsView],
  );
  const [actionError, setActionError] = useState<ApiError>();

  // Until a view is chosen, phones start on cards (the table would need sideways scrolling).
  useEffect(() => {
    if (savedView) setViewState(savedView);
    else if (window.matchMedia?.("(max-width: 767px)").matches) setViewState("cards");
  }, [savedView]);

  const all = useMemo(() => projects.data ?? [], [projects.data]);
  const visible = useMemo(() => filterProjects(all, filters), [all, filters]);
  const { rename, archive, restore, remove } = projects;
  const actions = useMemo(() => ({ rename, archive, restore, remove }), [rename, archive, restore, remove]);

  const onResult = useCallback(
    (kind: ProjectActionKind, res: ApiResponse<Project>) => {
      if (res.ok) {
        setActionError(undefined);
        toast.success(t(`projects.feedback.${feedbackKey[kind]}`));
      } else if (kind !== "rename") {
        setActionError(res); // rename shows its error inside the dialog
      }
    },
    [t],
  );

  const newProject = (
    <Button asChild>
      <Link href="/projects/new">
        <Plus aria-hidden />
        {t("projects.newProject")}
      </Link>
    </Button>
  );

  let content: React.ReactNode;
  if (projects.status === "loading") {
    content = <Skeleton variant="table" count={6} />;
  } else if (projects.status === "error" && projects.error) {
    content = (
      <ErrorState variant="page" {...errorStateProps(projects.error, projects.reload)} retrying={projects.refreshing} />
    );
  } else if (all.length === 0) {
    content = <EmptyState title={t("projects.empty.title")} description={t("projects.empty.description")} action={newProject} />;
  } else {
    content = (
      <div className="flex flex-col gap-4">
        <ProjectsToolbar
          filters={filters}
          onFiltersChange={setFilters}
          view={view}
          onViewChange={setView}
          resultCount={visible.length}
        />
        {projects.error && <ErrorState {...errorStateProps(projects.error, projects.reload)} />}
        {actionError && <ErrorState {...errorStateProps(actionError)} />}
        {visible.length === 0 ? (
          <EmptyState
            variant="filtered"
            title={t("projects.filteredEmpty.title")}
            description={t("projects.filteredEmpty.description")}
            action={
              <Button variant="secondary" onClick={() => setFilters(defaultProjectFilters)}>
                {t("projects.toolbar.clear")}
              </Button>
            }
          />
        ) : view === "table" ? (
          <ProjectsTable projects={visible} actions={actions} onResult={onResult} />
        ) : (
          <ul className="grid grid-cols-1 gap-4 tablet:grid-cols-2 laptop:grid-cols-3">
            {visible.map((p) => (
              <li key={p.id} className="flex">
                <ProjectCard project={p} actions={actions} onResult={onResult} />
              </li>
            ))}
          </ul>
        )}
      </div>
    );
  }

  return (
    <ModuleShell
      title={t("nav.projects")}
      description={t("projects.description")}
      actions={
        <>
          {projects.origin && <AiBadge origin={projects.origin} />}
          {newProject}
        </>
      }
    >
      {content}
    </ModuleShell>
  );
}
