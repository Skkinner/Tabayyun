/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/dashboard/ProjectList.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: ProjectList — Active/completed projects with progress and Continue (opens
 *   project.currentStage route). Used on /dashboard (Main dashboard).
 *
 * Responsibilities:
 *   - Active/completed projects with progress and Continue (opens project.currentStage route).
 *   - Page context (P02): Show everything in progress and let the user start or resume work.
 *
 * Implementation Steps:
 *   1. Define ProjectListProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Active/completed projects with progress and Continue (opens project.currentStage
 *      route).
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
 *   - export function ProjectList(props: ProjectListProps)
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
 *   - [Page spec P02] Empty state for first-time user; populated state from seeds; Continue opens
 *     currentStage; pending reviews link to the approval page.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *   - Component test for ProjectList: renders with fixture data in EN and AR; key interactions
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

import Link from "next/link";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { ArrowRight } from "lucide-react";
import type { ApiError, DataOrigin } from "@/contracts/common";
import type { Project } from "@/contracts/project";
import { AiBadge } from "@/components/shared/AiBadge";
import { ErrorState } from "@/components/shared/ErrorState";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { Skeleton } from "@/components/shared/Skeleton";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { Button } from "@/components/ui/button";
import { errorStateProps } from "@/lib/api";
import { cn } from "@/lib/utils";
import { continueRoute, isActiveProject, stageProgress } from "../../navigation";
import { projectStatusVariant } from "../status";

export interface ProjectListProps {
  projects: Project[] | undefined;
  loading?: boolean;
  error?: ApiError;
  onRetry?: () => void;
  origin?: DataOrigin;
  /** Most projects per tab. Default 5. */
  limit?: number;
}

type Tab = "active" | "completed";

/** Active / completed projects with stage progress and Continue (opens project.currentStage). */
export function ProjectList({ projects, loading, error, onRetry, origin, limit = 5 }: ProjectListProps) {
  const t = useTranslations("platform");
  const [tab, setTab] = useState<Tab>("active");
  const list = (projects ?? []).filter((p) => (tab === "active" ? isActiveProject(p) : p.status === "completed"));

  let body: React.ReactNode;
  if (loading) body = <Skeleton variant="table" count={3} />;
  else if (error && !projects) body = <ErrorState {...errorStateProps(error, onRetry)} />;
  else if (list.length === 0) {
    body = <p className="py-6 text-center text-sm text-muted">{t(tab === "active" ? "dashboard.projects.emptyActive" : "dashboard.projects.emptyCompleted")}</p>;
  } else {
    body = (
      <ul className="flex flex-col divide-y divide-border">
        {list.slice(0, limit).map((p) => {
          const progress = stageProgress(p);
          return (
            <li key={p.id} className="flex flex-col gap-3 py-3 first:pt-0 last:pb-0 tablet:flex-row tablet:items-center">
              <div className="flex min-w-0 flex-1 flex-col gap-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="truncate font-medium" dir="auto">{p.name}</span>
                  <StatusBadge variant={projectStatusVariant[p.status]}>{t(`projectStatus.${p.status}`)}</StatusBadge>
                </div>
                <span className="truncate text-sm text-muted" dir="auto">{p.organization}</span>
                <ProgressBar
                  steps={progress}
                  label={t("dashboard.projects.stage", { stage: t(`stepper.stages.${p.currentStage}`) })}
                  showValue
                  className="max-w-md"
                />
              </div>
              <Button asChild variant={tab === "active" ? "primary" : "secondary"} size="sm">
                <Link href={continueRoute(p)} aria-label={t("dashboard.projects.continueProject", { name: p.name })}>
                  {t(tab === "active" ? "dashboard.projects.continue" : "dashboard.projects.openReport")}
                  <ArrowRight aria-hidden className="rtl:-scale-x-100" />
                </Link>
              </Button>
            </li>
          );
        })}
      </ul>
    );
  }

  return (
    <section aria-labelledby="dash-projects" className="flex h-full flex-col gap-4 rounded-lg border border-border bg-surface p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <h2 id="dash-projects" className="text-lg font-semibold">{t("dashboard.projects.title")}</h2>
          {origin && <AiBadge origin={origin} />}
        </div>
        <div className="flex items-center gap-2">
          <div role="group" aria-label={t("dashboard.projects.title")} className="inline-flex rounded-sm border border-border p-0.5">
            {(["active", "completed"] as const).map((key) => (
              <button
                key={key}
                type="button"
                aria-pressed={tab === key}
                onClick={() => setTab(key)}
                className={cn(
                  "rounded-sm px-3 py-1 text-sm",
                  tab === key ? "bg-accent font-medium text-accent-foreground" : "text-muted hover:text-text",
                )}
              >
                {t(`dashboard.projects.${key}`)}
              </button>
            ))}
          </div>
          <Button asChild variant="link" size="sm">
            <Link href="/projects">{t("dashboard.projects.viewAll")}</Link>
          </Button>
        </div>
      </div>
      {body}
    </section>
  );
}
