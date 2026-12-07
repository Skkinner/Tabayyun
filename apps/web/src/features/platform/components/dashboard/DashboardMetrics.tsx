/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/dashboard/DashboardMetrics.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: DashboardMetrics — Four MetricCards: active projects, pending reviews, workflows, hours
 *   saved (est.). Used on /dashboard (Main dashboard).
 *
 * Responsibilities:
 *   - Four MetricCards: active projects, pending reviews, workflows, hours saved (est.).
 *   - Page context (P02): Show everything in progress and let the user start or resume work.
 *
 * Implementation Steps:
 *   1. Define DashboardMetricsProps using types from contracts/project.ts, contracts/agents.ts;
 *      do not redefine contract types locally.
 *   2. Render: Four MetricCards: active projects, pending reviews, workflows, hours saved
 *      (est.).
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
 *   - export function DashboardMetrics(props: DashboardMetricsProps)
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
 *   - Component test for DashboardMetrics: renders with fixture data in EN and AR; key
 *     interactions fire callbacks.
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
import type { DataOrigin } from "@/contracts/common";
import { MetricCard } from "@/components/shared/MetricCard";
import { useFormat } from "@/lib/format";

export interface MetricValue {
  loading?: boolean;
  /** Failed or not available: the card shows "—" with an explanation. */
  unavailable?: boolean;
  value?: number | null;
  origin?: DataOrigin;
}

export interface DashboardMetricsProps {
  activeProjects: MetricValue;
  pendingReviews: MetricValue;
  workflows: MetricValue;
  hoursSaved: MetricValue;
}

/** Four key numbers: active projects, pending reviews, workflows, hours saved (est.). */
export function DashboardMetrics({
  activeProjects,
  pendingReviews,
  workflows,
  hoursSaved,
}: DashboardMetricsProps) {
  const t = useTranslations("platform.dashboard.metrics");
  const format = useFormat();
  const cards = [
    { key: "activeProjects", metric: activeProjects, href: "/projects" },
    { key: "pendingReviews", metric: pendingReviews, href: undefined },
    { key: "workflows", metric: workflows, href: "/automations" },
    { key: "hoursSaved", metric: hoursSaved, href: undefined },
  ] as const;

  return (
    <section aria-label={t("label")} className="grid grid-cols-12 gap-4">
      {cards.map(({ key, metric, href }, i) => {
        const missing =
          metric.unavailable ||
          metric.value === null ||
          (!metric.loading && metric.value === undefined);
        return (
          <div
            key={key}
            className="col-span-12 duration-500 animate-in fade-in fill-mode-both slide-in-from-bottom-2 tablet:col-span-6 laptop:col-span-3 [&>*]:h-full"
            style={{ animationDelay: `${i * 40}ms` }}
          >
            <MetricCard
              label={t(key)}
              value={metric.value == null ? "" : format.number(metric.value)}
              loading={metric.loading}
              error={missing}
              origin={missing ? undefined : metric.origin}
              href={href}
            />
          </div>
        );
      })}
    </section>
  );
}
