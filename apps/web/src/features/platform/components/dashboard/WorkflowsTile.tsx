/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/dashboard/WorkflowsTile.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: WorkflowsTile — Existing Watch Me Work workflows from the wmw ModuleSummary. Used on
 *   /dashboard (Main dashboard).
 *
 * Responsibilities:
 *   - Existing Watch Me Work workflows from the wmw ModuleSummary.
 *   - Page context (P02): Show everything in progress and let the user start or resume work.
 *
 * Implementation Steps:
 *   1. Define WorkflowsTileProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Existing Watch Me Work workflows from the wmw ModuleSummary.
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
 *   - export function WorkflowsTile(props: WorkflowsTileProps)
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
 *   - Component test for WorkflowsTile: renders with fixture data in EN and AR; key interactions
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
import { Workflow } from "lucide-react";
import type { ModuleSummary } from "@/contracts/agents";
import type { DataOrigin } from "@/contracts/common";
import { AiBadge } from "@/components/shared/AiBadge";
import { Skeleton } from "@/components/shared/Skeleton";
import { Button } from "@/components/ui/button";
import { useFormat } from "@/lib/format";

export interface WorkflowsTileProps {
  summary: ModuleSummary | undefined;
  loading?: boolean;
  /** The wmw summary failed: say so, keep the link. */
  unavailable?: boolean;
  origin?: DataOrigin;
}

/** Existing Watch Me Work workflows, from the wmw ModuleSummary. */
export function WorkflowsTile({ summary, loading, unavailable, origin }: WorkflowsTileProps) {
  const t = useTranslations("platform.dashboard.workflows");
  const format = useFormat();

  return (
    <section aria-labelledby="dash-workflows" className="flex h-full flex-col gap-3 rounded-lg border border-border bg-surface p-5">
      <div className="flex items-center gap-2">
        <Workflow aria-hidden className="size-5 text-primary" />
        <h2 id="dash-workflows" className="text-lg font-semibold">{t("title")}</h2>
        {origin && !unavailable && <AiBadge origin={origin} />}
      </div>
      {loading ? (
        <Skeleton variant="text" count={2} />
      ) : unavailable || !summary ? (
        <p className="text-sm text-muted">{t("unavailable")}</p>
      ) : (
        <div className="flex flex-col gap-1 text-sm">
          <p className="font-medium">{t("active", { count: summary.active })}</p>
          <p className="text-muted">{t("pending", { count: summary.pendingReviews })}</p>
          {summary.lastActivityAt && (
            <p className="text-muted">{t("lastActivity", { time: format.relative(summary.lastActivityAt) })}</p>
          )}
        </div>
      )}
      <Button asChild variant="secondary" size="sm" className="self-start">
        <Link href="/automations">{t("open")}</Link>
      </Button>
    </section>
  );
}
