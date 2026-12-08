/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/AgentEventItem.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.5 Agent activity drawer (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.5 (Sat 5 Dec)
 *
 * Purpose: AgentEventItem: One AgentEvent row in the drawer: agent UI name (Discovery, Profiling,
 *   Cleaning, Matching, Feasibility, Reporting, Workflow Analysis, Automation Agent), action,
 *   status, time, progress, artifact link, approval link, Simulated label.
 *
 * Responsibilities:
 *   - One AgentEvent row in the drawer: agent UI name (Discovery, Profiling, Cleaning, Matching,
 *     Feasibility, Reporting, Workflow Analysis, Automation Agent), action, status, time,
 *     progress, artifact link, approval link, Simulated label.
 *
 * Implementation Steps:
 *   1. Define the props interface for AgentEventItem using types from src/contracts (no local
 *      re-definitions of contract types).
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
 *   - export function AgentEventItem(props: AgentEventItemProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.5 depends on] 1.2.4
 *   - src/styles/tokens.css
 *   - src/components/ui primitives
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - status "failed" → red with message; "awaiting_approval" → link to the page that owns the
 *     approval.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *
 * Testing Instructions:
 *   - [WBS 1.3.5] Test with mocked EventSource.
 *   - Render test for every variant of AgentEventItem; RTL snapshot; keyboard interaction where
 *     interactive.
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

import Link from "next/link";
import { useTranslations } from "next-intl";
import { ArrowRight, ExternalLink } from "lucide-react";
import type { AgentEvent } from "@/contracts/agents";
import { useFormat } from "@/lib/format";
import { approvalRoute } from "@/lib/routes";
import { cn } from "@/lib/utils";
import { AiBadge } from "./AiBadge";
import { ProgressBar } from "./ProgressBar";
import { StatusBadge, type StatusVariant } from "./StatusBadge";

const statusVariant: Record<AgentEvent["status"], StatusVariant> = {
  queued: "neutral",
  running: "info",
  succeeded: "success",
  warning: "warning",
  failed: "error",
  awaiting_approval: "warning",
};

/** Timeline marker colour per status (the status text and badge stay; colour is never the only cue). */
const markerColour: Record<StatusVariant, string> = {
  neutral: "bg-muted",
  info: "bg-info",
  success: "bg-success",
  warning: "bg-warning",
  error: "bg-error",
  simulated: "bg-muted",
};

export interface AgentEventItemProps {
  event: AgentEvent;
  /** Hide the agent name (e.g. when the list is already filtered to one agent). */
  hideAgent?: boolean;
  /** Called when a link inside the item is followed (the drawer closes itself). */
  onNavigate?: () => void;
  className?: string;
}

/**
 * One observable agent action: agent, action, status, time, progress, artifact link, approval link
 * and the Simulated label. Only the event's action and message are shown — never model reasoning.
 */
export function AgentEventItem({ event, hideAgent, onNavigate, className }: AgentEventItemProps) {
  const t = useTranslations("platform");
  const format = useFormat();
  const failed = event.status === "failed";
  const warning = event.status === "warning";
  const showProgress = (event.status === "running" || event.status === "queued") && typeof event.progress === "number";

  return (
    <article
      aria-label={`${t(`agents.${event.agent}`)}: ${event.action}`}
      className={cn(
        "relative flex flex-col gap-1.5 border-s-2 ps-3",
        failed ? "border-error" : warning || event.status === "awaiting_approval" ? "border-warning" : "border-transparent",
        className,
      )}
    >
      <span
        aria-hidden
        className={cn("absolute -start-[1.4rem] top-1.5 size-2 rotate-45 ring-4 ring-surface", markerColour[statusVariant[event.status]])}
      />
      <div className="flex items-start justify-between gap-2">
        <span className="min-w-0 text-sm font-medium" dir="auto">
          {event.action}
        </span>
        <StatusBadge variant={statusVariant[event.status]} className="shrink-0">
          {t(`eventStatus.${event.status}`)}
        </StatusBadge>
      </div>

      {event.message && (
        <p className={cn("text-sm", failed ? "text-error" : warning ? "text-warning" : "text-muted")} dir="auto">
          {event.message}
        </p>
      )}

      {showProgress && <ProgressBar value={event.progress} showValue label={event.action} />}

      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted">
        {!hideAgent && <span>{t(`agents.${event.agent}`)}</span>}
        {!hideAgent && <span aria-hidden>·</span>}
        <time dateTime={event.at} title={format.date(event.at, { dateStyle: "medium", timeStyle: "short" })}>
          {format.relative(event.at)}
        </time>
        {event.simulated && <AiBadge origin="simulated" />}
      </div>

      {(event.artifact || event.status === "awaiting_approval") && (
        <div className="flex flex-wrap gap-3 text-sm">
          {event.artifact && (
            <Link
              href={event.artifact.href}
              onClick={onNavigate}
              className="inline-flex items-center gap-1 rounded-md text-primary underline-offset-4 hover:underline"
            >
              <ExternalLink aria-hidden className="size-3.5" />
              <span dir="auto">{event.artifact.label}</span>
            </Link>
          )}
          {event.status === "awaiting_approval" && (
            <Link
              href={approvalRoute(event)}
              onClick={onNavigate}
              className="inline-flex items-center gap-1 rounded-md font-medium text-primary underline-offset-4 hover:underline"
            >
              {t("activity.openApproval")}
              <ArrowRight aria-hidden className="size-3.5 rtl:-scale-x-100" />
            </Link>
          )}
        </div>
      )}
    </article>
  );
}
