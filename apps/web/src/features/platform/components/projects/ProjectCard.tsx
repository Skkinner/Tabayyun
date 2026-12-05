/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/projects/ProjectCard.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: ProjectCard — Card view of a project with stage and Continue. Used on /projects
 *   (Project management).
 *
 * Responsibilities:
 *   - Card view of a project with stage and Continue.
 *   - Page context (P03): Find, resume and manage AI projects.
 *
 * Implementation Steps:
 *   1. Define ProjectCardProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Card view of a project with stage and Continue.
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
 *   - export function ProjectCard(props: ProjectCardProps)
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
 *   - Component test for ProjectCard: renders with fixture data in EN and AR; key interactions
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
import type { ApiResponse } from "@/contracts/common";
import type { Project } from "@/contracts/project";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { Badge } from "@/components/ui/badge";
import { useFormat } from "@/lib/format";
import { stageProgress } from "../../navigation";
import { projectStatusVariant } from "../status";
import { type ProjectActionHandlers, type ProjectActionKind, RowActions } from "./RowActions";

export interface ProjectCardProps {
  project: Project;
  actions: ProjectActionHandlers;
  onResult?: (kind: ProjectActionKind, result: ApiResponse<Project>, project: Project) => void;
}

/** Card view of a project: status, current stage with progress, dates and the row actions. */
export function ProjectCard({ project, actions, onResult }: ProjectCardProps) {
  const t = useTranslations("platform");
  const format = useFormat();
  const progress = stageProgress(project);

  return (
    <article
      aria-labelledby={`project-${project.id}`}
      className="flex w-full flex-col gap-3 rounded-md border border-border bg-surface p-4"
    >
      <div className="flex flex-wrap items-center gap-2">
        <StatusBadge variant={projectStatusVariant[project.status]}>{t(`projectStatus.${project.status}`)}</StatusBadge>
        {project.demo && <Badge>{t("projects.demo", { demo: project.demo })}</Badge>}
      </div>
      <div className="flex min-w-0 flex-col gap-0.5">
        <h3 id={`project-${project.id}`} className="truncate text-base font-semibold" dir="auto">
          {project.name}
        </h3>
        <p className="truncate text-sm text-muted" dir="auto">
          {project.organization}
        </p>
      </div>
      <div className="flex flex-col gap-1">
        <span className="text-sm">{t(`stepper.stages.${project.currentStage}`)}</span>
        <ProgressBar steps={progress} showValue label={t("projects.columns.stage")} />
      </div>
      <p className="text-xs text-muted">{t("projects.updated", { date: format.date(project.updatedAt) })}</p>
      <RowActions project={project} actions={actions} onResult={onResult} className="mt-auto" />
    </article>
  );
}
