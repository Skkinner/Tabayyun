/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/dashboard/PendingReviews.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: PendingReviews — Pending HumanApprovalRequests linking to the page that owns each
 *   approval. Used on /dashboard (Main dashboard).
 *
 * Responsibilities:
 *   - Pending HumanApprovalRequests linking to the page that owns each approval.
 *   - Page context (P02): Show everything in progress and let the user start or resume work.
 *
 * Implementation Steps:
 *   1. Define PendingReviewsProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Pending HumanApprovalRequests linking to the page that owns each approval.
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
 *   - export function PendingReviews(props: PendingReviewsProps)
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
 *   - Component test for PendingReviews: renders with fixture data in EN and AR; key interactions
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
import { ArrowRight } from "lucide-react";
import type { HumanApprovalRequest } from "@/contracts/agents";
import type { ApiError, DataOrigin } from "@/contracts/common";
import { AiBadge } from "@/components/shared/AiBadge";
import { ErrorState } from "@/components/shared/ErrorState";
import { Skeleton } from "@/components/shared/Skeleton";
import { Button } from "@/components/ui/button";
import { errorStateProps } from "@/lib/api";
import { approvalRoute } from "../../navigation";

export interface PendingReviewsProps {
  approvals: HumanApprovalRequest[] | undefined;
  loading?: boolean;
  error?: ApiError;
  onRetry?: () => void;
  origin?: DataOrigin;
  limit?: number;
}

/** Pending HumanApprovalRequests, each linking to the page that owns the approval. */
export function PendingReviews({ approvals, loading, error, onRetry, origin, limit = 5 }: PendingReviewsProps) {
  const t = useTranslations("platform");
  const list = approvals ?? [];

  let body: React.ReactNode;
  if (loading) body = <Skeleton variant="text" count={3} />;
  else if (error && !approvals) body = <ErrorState {...errorStateProps(error, onRetry)} />;
  else if (list.length === 0) body = <p className="py-4 text-sm text-muted">{t("dashboard.reviews.empty")}</p>;
  else {
    body = (
      <ul className="flex flex-col divide-y divide-border">
        {list.slice(0, limit).map((a) => (
          <li key={a.id} className="flex items-start gap-3 py-3 first:pt-0 last:pb-0">
            <div className="flex min-w-0 flex-1 flex-col gap-0.5">
              <span className="font-medium" dir="auto">{a.title}</span>
              <span className="line-clamp-2 text-sm text-muted" dir="auto">{a.question}</span>
              <span className="text-xs text-muted">{t(`agents.${a.agent}`)}</span>
            </div>
            <Button asChild variant="secondary" size="sm">
              <Link href={approvalRoute(a)} aria-label={t("dashboard.reviews.openNamed", { title: a.title })}>
                {t("dashboard.reviews.open")}
                <ArrowRight aria-hidden className="rtl:-scale-x-100" />
              </Link>
            </Button>
          </li>
        ))}
      </ul>
    );
  }

  return (
    <section aria-labelledby="dash-reviews" className="flex h-full flex-col gap-4 rounded-lg border border-border bg-surface p-5">
      <div className="flex items-center gap-2">
        <h2 id="dash-reviews" className="text-lg font-semibold">{t("dashboard.reviews.title")}</h2>
        {origin && <AiBadge origin={origin} />}
      </div>
      {body}
    </section>
  );
}
