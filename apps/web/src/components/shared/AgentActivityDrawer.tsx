/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/AgentActivityDrawer.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.5 Agent activity drawer (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.5 (Sat 5 Dec)
 *
 * Purpose: AgentActivityDrawer: Global drawer (page G1) reading the SSE stream: filter by agent;
 *   status, time, progress, artifact link, warnings, approval requests. Shows actions only, never
 *   model reasoning.
 *
 * Responsibilities:
 *   - Global drawer (page G1) reading the SSE stream: filter by agent; status, time, progress,
 *     artifact link, warnings, approval requests. Shows actions only, never model reasoning.
 *   - Purpose (section 12): Observable agent actions.
 *   - Variants: project scope, workflow scope.
 *   - Appearance: Sheet 420 px, event list.
 *   - Interaction: Filter, open artifact, go to approval.
 *   - Page G1 spec: Show observable agent actions across the project or workflow. Components:
 *     Sheet, AgentFilter, AgentEventItem, ProgressBar, ApprovalLink.
 *
 * Implementation Steps:
 *   1. Define the props interface for AgentActivityDrawer using types from src/contracts (no
 *      local re-definitions of contract types).
 *   2. Build it from shadcn/ui primitives in components/ui and design tokens (no raw hex
 *      colours, no gradients, one shadow level only on dialogs/drawer).
 *   3. Implement each listed variant and the loading / disabled / error presentations.
 *   4. Use logical CSS (ms-*, me-*, start, end) so RTL needs no overrides; mirror directional
 *      icons only.
 *   5. Take all user-visible text as props or translated keys — no hard-coded strings.
 *   6. Write a render test per variant in EN and AR.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function AgentActivityDrawer(props: AgentActivityDrawerProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.5 depends on] 1.2.4
 *   - lib/sse.ts
 *   - contracts/agents.ts (AgentEvent)
 *   - components/ui/sheet.tsx
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Event skeleton.
 *   - Error: Failed event red with message.
 *   - Arabic / RTL: Opens from left.
 *   - Accessibility: aria-live for new events.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *   - [Page spec G1] Name, action, status, time, progress, artifact, warning, approval request; no
 *     model reasoning; Simulated label.
 *
 * Testing Instructions:
 *   - [WBS 1.3.5] Test with mocked EventSource.
 *   - Test with a mocked EventSource (1.3.5).
 *
 * Integration Notes: Released in a shared release; module owners import it from src/components and
 *   review M1 PRs that change it (≤ 15 min).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import { useTranslations } from "next-intl";
import { useId, useMemo, useState } from "react";
import { X } from "lucide-react";
import type { AgentEvent, AgentName } from "@/contracts/agents";
import { BrandLogo } from "@/components/brand";
import { Sheet, SheetClose, SheetContent, SheetDescription, SheetTitle } from "@/components/ui/sheet";
import { errorStateProps } from "@/lib/api";
import type { ActivityScope } from "@/lib/routes";
import { type UseAgentEventsOptions, useAgentEvents } from "@/lib/sse";
import { AgentEventItem } from "./AgentEventItem";
import { ErrorState } from "./ErrorState";
import { Skeleton } from "./Skeleton";
import { StatusBadge } from "./StatusBadge";

export const AGENTS: readonly AgentName[] = [
  "discovery",
  "profiling",
  "cleaning",
  "matching",
  "feasibility",
  "reporting",
  "workflow_analysis",
  "automation",
];

export interface AgentActivityDrawerProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  /** A project, a workflow, or nothing for all activity. */
  scope?: ActivityScope;
  /** Passed to useAgentEvents (tests override the data source). */
  streamOptions?: Omit<UseAgentEventsOptions, "enabled">;
}

/**
 * Global agent activity drawer (page G1): live AgentEvents from the SSE stream for the current
 * project or workflow, filterable by agent. The stream is open only while the drawer is.
 * 420 px sheet at the inline end (right in English, left in Arabic).
 */
export function AgentActivityDrawer({ open, onOpenChange, scope = {}, streamOptions }: AgentActivityDrawerProps) {
  const t = useTranslations("platform");
  const id = useId();
  const [agent, setAgent] = useState<AgentName | "all">("all");
  const { events, status, error } = useAgentEvents(scope, { ...streamOptions, enabled: open });

  const visible = useMemo(
    () => (agent === "all" ? events : events.filter((e: AgentEvent) => e.agent === agent)),
    [events, agent],
  );
  const scopeKey = scope.projectId ? "project" : scope.workflowId ? "workflow" : "all";
  const loading = status === "connecting" && events.length === 0 && !error;

  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="end" aria-describedby={`${id}-desc`}>
        <div className="flex items-start gap-3 border-b border-border px-5 py-4">
          <div className="flex min-w-0 flex-1 flex-col gap-1">
            <div className="flex items-center gap-2">
              <BrandLogo variant="symbol" tone="reversed" size={32} clearSpace={false} decorative className="rounded-md bg-sidebar" />
              <SheetTitle className="text-lg font-semibold">{t("activity.title")}</SheetTitle>
              {status === "open" ? (
                <StatusBadge variant="success">{t("activity.live")}</StatusBadge>
              ) : status === "connecting" && !loading ? (
                <StatusBadge variant="neutral">{t("activity.reconnecting")}</StatusBadge>
              ) : null}
            </div>
            <SheetDescription id={`${id}-desc`} className="text-sm text-muted">
              {t(`activity.scope.${scopeKey}`)}
            </SheetDescription>
          </div>
          <SheetClose
            aria-label={t("activity.close")}
            className="flex size-9 shrink-0 items-center justify-center rounded-md text-muted hover:bg-accent hover:text-text"
          >
            <X aria-hidden className="size-5" />
          </SheetClose>
        </div>

        <div className="flex items-center gap-2 border-b border-border px-5 py-3">
          <label htmlFor={`${id}-agent`} className="text-sm text-muted">
            {t("activity.filter")}
          </label>
          <select
            id={`${id}-agent`}
            value={agent}
            onChange={(e) => setAgent(e.target.value as AgentName | "all")}
            className="h-9 min-w-0 flex-1 rounded-md border border-border bg-surface px-2 text-sm text-text"
          >
            <option value="all">{t("activity.allAgents")}</option>
            {AGENTS.map((a) => (
              <option key={a} value={a}>
                {t(`agents.${a}`)}
              </option>
            ))}
          </select>
        </div>

        <div className="flex-1 overflow-y-auto px-5 py-4">
          {error && <ErrorState {...errorStateProps(error)} className="mb-4" />}
          {loading ? (
            <Skeleton variant="text" count={6} />
          ) : visible.length === 0 ? (
            <p className="py-8 text-center text-sm text-muted">
              {t(agent === "all" ? "activity.empty" : "activity.emptyFiltered")}
            </p>
          ) : null}
          {/* Always mounted so screen readers announce events that arrive while the drawer is open. */}
          <ol aria-live="polite" aria-label={t("activity.title")} className="ms-1 flex flex-col gap-5 border-s border-border ps-5">
            {!loading &&
              visible.map((e) => (
                <li key={e.id}>
                  <AgentEventItem event={e} hideAgent={agent !== "all"} onNavigate={() => onOpenChange(false)} />
                </li>
              ))}
          </ol>
        </div>
      </SheetContent>
    </Sheet>
  );
}
