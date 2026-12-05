/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/projects/ProjectsTable.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: ProjectsTable — DataTable: name · org · status · stage · created · updated · actions.
 *   Used on /projects (Project management).
 *
 * Responsibilities:
 *   - DataTable: name · org · status · stage · created · updated · actions.
 *   - Page context (P03): Find, resume and manage AI projects.
 *
 * Implementation Steps:
 *   1. Define ProjectsTableProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: DataTable: name · org · status · stage · created · updated · actions.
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
 *   - export function ProjectsTable(props: ProjectsTableProps)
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
 *   - Component test for ProjectsTable: renders with fixture data in EN and AR; key interactions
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
import { useMemo } from "react";
import type { ApiResponse } from "@/contracts/common";
import type { Project, ProjectStatus } from "@/contracts/project";
import { DataTable, type DataTableColumn, dataTableColumns } from "@/components/shared/DataTable";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { useFormat } from "@/lib/format";
import { projectStatusVariant } from "../status";
import { type ProjectActionHandlers, type ProjectActionKind, RowActions } from "./RowActions";

export interface ProjectsTableProps {
  projects: Project[];
  actions: ProjectActionHandlers;
  onResult?: (kind: ProjectActionKind, result: ApiResponse<Project>, project: Project) => void;
  loading?: boolean;
}

const col = dataTableColumns<Project>();

/** name · org · status · stage · created · updated · actions (sortable). */
export function ProjectsTable({ projects, actions, onResult, loading }: ProjectsTableProps) {
  const t = useTranslations("platform");
  const format = useFormat();

  const columns = useMemo<DataTableColumn<Project>[]>(
    () => [
      col.accessor("name", {
        header: () => t("projects.columns.name"),
        cell: (info) => (
          <span className="font-medium" dir="auto">
            {info.getValue()}
          </span>
        ),
        sortFn: "text",
      }),
      col.accessor("organization", {
        header: () => t("projects.columns.organization"),
        cell: (info) => <span dir="auto">{info.getValue()}</span>,
        sortFn: "text",
      }),
      col.accessor("status", {
        header: () => t("projects.columns.status"),
        cell: (info) => {
          const status = info.getValue() as ProjectStatus;
          return <StatusBadge variant={projectStatusVariant[status]}>{t(`projectStatus.${status}`)}</StatusBadge>;
        },
      }),
      col.accessor("currentStage", {
        header: () => t("projects.columns.stage"),
        cell: (info) => t(`stepper.stages.${info.getValue()}`),
      }),
      col.accessor("createdAt", {
        header: () => t("projects.columns.created"),
        cell: (info) => (
          <time dateTime={info.getValue()} className="whitespace-nowrap">
            {format.date(info.getValue())}
          </time>
        ),
        sortFn: "datetime",
      }),
      col.accessor("updatedAt", {
        header: () => t("projects.columns.updated"),
        cell: (info) => (
          <time dateTime={info.getValue()} className="whitespace-nowrap">
            {format.date(info.getValue())}
          </time>
        ),
        sortFn: "datetime",
      }),
      col.display({
        id: "actions",
        header: () => <span className="sr-only">{t("projects.columns.actions")}</span>,
        cell: (info) => <RowActions project={info.row.original} actions={actions} onResult={onResult} />,
      }),
    ],
    [t, format, actions, onResult],
  );

  return (
    <DataTable
      columns={columns}
      data={projects}
      caption={t("projects.caption")}
      getRowId={(p) => p.id}
      sortable
      loading={loading}
    />
  );
}
