/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/dashboard/RecentActivity.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: RecentActivity — Latest AgentEvents (12 in the seed) with agent, action, status and
 *   time. Used on /dashboard (Main dashboard).
 *
 * Responsibilities:
 *   - Latest AgentEvents (12 in the seed) with agent, action, status and time.
 *   - Page context (P02): Show everything in progress and let the user start or resume work.
 *
 * Implementation Steps:
 *   1. Define RecentActivityProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Latest AgentEvents (12 in the seed) with agent, action, status and time.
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
 *   - export function RecentActivity(props: RecentActivityProps)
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
 *   - Component test for RecentActivity: renders with fixture data in EN and AR; key interactions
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
import type { AgentEvent } from "@/contracts/agents";
import { AgentEventItem } from "@/components/shared/AgentEventItem";
import { Skeleton } from "@/components/shared/Skeleton";
import { StatusBadge } from "@/components/shared/StatusBadge";
import type { StreamStatus } from "@/lib/sse";

export interface RecentActivityProps {
  events: AgentEvent[];
  status: StreamStatus;
}

/** Latest AgentEvents with agent, action, status and time; updates live from the SSE stream. */
export function RecentActivity({ events, status }: RecentActivityProps) {
  const t = useTranslations("platform");
  const loading = status === "connecting" && events.length === 0;

  return (
    <section aria-labelledby="dash-activity" className="flex flex-col gap-4 rounded-md border border-border bg-surface p-4">
      <div className="flex items-center justify-between gap-2">
        <h2 id="dash-activity" className="text-lg font-semibold">{t("dashboard.activity.title")}</h2>
        {status === "open" && (
          <StatusBadge variant="success">{t("dashboard.activity.live")}</StatusBadge>
        )}
        {status === "connecting" && events.length > 0 && (
          <StatusBadge variant="neutral">{t("dashboard.activity.reconnecting")}</StatusBadge>
        )}
      </div>
      {loading ? (
        <Skeleton variant="text" count={4} />
      ) : events.length === 0 ? (
        <p className="py-4 text-sm text-muted">{t("dashboard.activity.empty")}</p>
      ) : (
        <ol aria-live="polite" className="flex flex-col divide-y divide-border">
          {events.map((e) => (
            <li key={e.id} className="py-3 first:pt-0 last:pb-0">
              <AgentEventItem event={e} />
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
