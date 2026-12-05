/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/projects/ProjectsToolbar.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: ProjectsToolbar — Search, status filter, stage filter and table/cards view toggle
 *   (filters combine). Used on /projects (Project management).
 *
 * Responsibilities:
 *   - Search, status filter, stage filter and table/cards view toggle (filters combine).
 *   - Page context (P03): Find, resume and manage AI projects.
 *
 * Implementation Steps:
 *   1. Define ProjectsToolbarProps using types from contracts/project.ts, contracts/agents.ts;
 *      do not redefine contract types locally.
 *   2. Render: Search, status filter, stage filter and table/cards view toggle (filters
 *      combine).
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "platform" next-intl namespace (features/platform/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/platform/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function ProjectsToolbar(props: ProjectsToolbarProps)
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *   - features/platform/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *   - [Page spec P03] All actions persist; filters combine; delete confirms; archived hidden by
 *     default with toggle.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *   - Component test for ProjectsToolbar: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import { useTranslations } from "next-intl";
import { useId } from "react";
import { LayoutGrid, Rows3, Search } from "lucide-react";
import type { DiscoveryStage, Project, ProjectStatus } from "@/contracts/project";
import { Input } from "@/components/ui/input";
import { STAGES } from "@/lib/project-repository";
import { cn } from "@/lib/utils";

export type ProjectsView = "table" | "cards";

export interface ProjectFilters {
  query: string;
  status: ProjectStatus | "all";
  stage: DiscoveryStage | "all";
  showArchived: boolean;
}

export const defaultProjectFilters: ProjectFilters = { query: "", status: "all", stage: "all", showArchived: false };

/** Statuses offered in the filter; archived has its own toggle. */
export const FILTER_STATUSES: readonly ProjectStatus[] = [
  "draft",
  "interviewing",
  "problem_approved",
  "data_preparation",
  "feasibility",
  "reporting",
  "completed",
];

const normalise = (s: string) => s.normalize("NFKC").toLocaleLowerCase().trim();

/** Filters combine: search AND status AND stage; archived only when the toggle is on. */
export function filterProjects(projects: readonly Project[], filters: ProjectFilters): Project[] {
  const q = normalise(filters.query);
  return projects.filter((p) => {
    if (p.status === "archived" && !filters.showArchived) return false;
    if (filters.status !== "all" && p.status !== filters.status) return false;
    if (filters.stage !== "all" && p.currentStage !== filters.stage) return false;
    if (q && ![p.name, p.organization, p.industry].some((field) => normalise(field ?? "").includes(q))) return false;
    return true;
  });
}

export function hasActiveFilters(filters: ProjectFilters): boolean {
  return filters.query.trim() !== "" || filters.status !== "all" || filters.stage !== "all" || filters.showArchived;
}

export interface ProjectsToolbarProps {
  filters: ProjectFilters;
  onFiltersChange: (filters: ProjectFilters) => void;
  view: ProjectsView;
  onViewChange: (view: ProjectsView) => void;
  /** Shown as "n projects" for screen readers and sighted users. */
  resultCount?: number;
}

const selectClass =
  "h-9 rounded-sm border border-border bg-surface px-2 text-sm text-text disabled:cursor-not-allowed disabled:opacity-50";

/** Search, status filter, stage filter, archived toggle and table/cards view toggle. */
export function ProjectsToolbar({ filters, onFiltersChange, view, onViewChange, resultCount }: ProjectsToolbarProps) {
  const t = useTranslations("platform");
  const id = useId();
  const set = <K extends keyof ProjectFilters>(key: K, value: ProjectFilters[K]) => onFiltersChange({ ...filters, [key]: value });

  return (
    <div role="search" aria-label={t("projects.toolbar.label")} className="flex flex-col gap-3">
      <div className="flex flex-wrap items-end gap-3">
        <div className="relative min-w-56 flex-1">
          <label htmlFor={`${id}-q`} className="sr-only">
            {t("projects.toolbar.search")}
          </label>
          <Search aria-hidden className="pointer-events-none absolute start-3 top-1/2 size-4 -translate-y-1/2 text-muted" />
          <Input
            id={`${id}-q`}
            type="search"
            value={filters.query}
            onChange={(e) => set("query", e.target.value)}
            placeholder={t("projects.toolbar.searchPlaceholder")}
            className="ps-9"
          />
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor={`${id}-status`} className="text-xs text-muted">
            {t("projects.toolbar.status")}
          </label>
          <select
            id={`${id}-status`}
            value={filters.status}
            onChange={(e) => set("status", e.target.value as ProjectFilters["status"])}
            className={selectClass}
          >
            <option value="all">{t("projects.toolbar.any")}</option>
            {FILTER_STATUSES.map((s) => (
              <option key={s} value={s}>
                {t(`projectStatus.${s}`)}
              </option>
            ))}
          </select>
        </div>
        <div className="flex flex-col gap-1">
          <label htmlFor={`${id}-stage`} className="text-xs text-muted">
            {t("projects.toolbar.stage")}
          </label>
          <select
            id={`${id}-stage`}
            value={filters.stage}
            onChange={(e) => set("stage", e.target.value as ProjectFilters["stage"])}
            className={selectClass}
          >
            <option value="all">{t("projects.toolbar.any")}</option>
            {STAGES.map((s) => (
              <option key={s} value={s}>
                {t(`stepper.stages.${s}`)}
              </option>
            ))}
          </select>
        </div>
        <label className="flex h-9 items-center gap-2 text-sm">
          <input
            type="checkbox"
            checked={filters.showArchived}
            onChange={(e) => set("showArchived", e.target.checked)}
            className="size-4 accent-[rgb(var(--color-primary))]"
          />
          {t("projects.toolbar.showArchived")}
        </label>
        <div role="group" aria-label={t("projects.toolbar.view")} className="inline-flex h-9 rounded-sm border border-border p-0.5">
          {(
            [
              ["table", Rows3],
              ["cards", LayoutGrid],
            ] as const
          ).map(([key, Icon]) => (
            <button
              key={key}
              type="button"
              aria-pressed={view === key}
              onClick={() => onViewChange(key)}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-sm px-3 text-sm",
                view === key ? "bg-accent font-medium text-accent-foreground" : "text-muted hover:text-text",
              )}
            >
              <Icon aria-hidden className="size-4" />
              {t(`projects.toolbar.${key}`)}
            </button>
          ))}
        </div>
      </div>
      {resultCount !== undefined && (
        <div className="flex items-center gap-3 text-sm text-muted">
          <p aria-live="polite">{t("projects.toolbar.results", { count: resultCount })}</p>
          {hasActiveFilters(filters) && (
            <button
              type="button"
              onClick={() => onFiltersChange(defaultProjectFilters)}
              className="text-primary underline-offset-4 hover:underline"
            >
              {t("projects.toolbar.clear")}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
