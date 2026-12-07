/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/Stepper.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: Stepper: The 8 discovery stages with done/current/upcoming/needs-review pills.
 *
 * Responsibilities:
 *   - The 8 discovery stages with done/current/upcoming/needs-review pills.
 *   - Purpose (section 12): Project stages.
 *   - Variants: 8 discovery stages.
 *   - Appearance: Pills: done, current, upcoming, needs review.
 *   - Interaction: Click done stages to revisit.
 *
 * Implementation Steps:
 *   1. Define the props interface for Stepper using types from src/contracts (no local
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
 *   - export function Stepper(props: StepperProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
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
 *   - Disabled: Future stages not clickable.
 *   - Error: Needs-review amber.
 *   - Arabic / RTL: Order runs right-to-left.
 *   - Accessibility: ol + aria-current="step".
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of Stepper; RTL snapshot; keyboard interaction where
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
import { Check, CircleAlert, Minus } from "lucide-react";
import type { DiscoveryStage, StageState } from "@/contracts/project";
import { cn } from "@/lib/utils";

export const discoveryStages: readonly DiscoveryStage[] = [
  "interview",
  "problem",
  "data",
  "quality",
  "cleaning",
  "integration",
  "feasibility",
  "report",
];

type PillState = "done" | "current" | "upcoming" | "needsReview" | "skipped";

function pillState(stage: DiscoveryStage, state: StageState, current: DiscoveryStage): PillState {
  if (stage === current) return "current";
  if (state === "done") return "done";
  if (state === "needs_review") return "needsReview";
  if (state === "skipped") return "skipped";
  return "upcoming";
}

const pillClass: Record<PillState, string> = {
  done: "border-border bg-surface text-text before:size-1.5 before:shrink-0 before:rotate-45 before:bg-copper hover:border-muted/50",
  current: "border-primary bg-primary text-primary-foreground",
  upcoming: "border-border bg-surface text-muted",
  needsReview: "border-warning/50 bg-warning/10 text-warning hover:bg-warning/15",
  skipped: "border-dashed border-border bg-transparent text-muted",
};

export interface StepperProps {
  /** Project.stages from the contract. */
  stages: Record<DiscoveryStage, StageState>;
  /** Project.currentStage. */
  current: DiscoveryStage;
  /** Link for a stage (e.g. stage => `/projects/${id}/${stage}`). Done and needs-review stages
   * become links; upcoming stages are never clickable. */
  hrefFor?: (stage: DiscoveryStage) => string;
  /** Subset/order of stages to show (defaults to all 8). */
  order?: readonly DiscoveryStage[];
  className?: string;
}

/** The discovery stages as pills, in reading order (right-to-left in Arabic). */
export function Stepper({ stages, current, hrefFor, order = discoveryStages, className }: StepperProps) {
  const t = useTranslations("platform.stepper");

  return (
    <nav aria-label={t("label")} className={cn("min-w-0 overflow-x-auto", className)}>
      <ol className="flex items-center gap-1.5">
        {order.map((stage, i) => {
          const state = pillState(stage, stages[stage] ?? "not_started", current);
          const name = t(`stages.${stage}`);
          const clickable = hrefFor && (state === "done" || state === "needsReview");
          const content = (
            <>
              {state === "done" && <Check aria-hidden className="size-3.5" />}
              {state === "needsReview" && <CircleAlert aria-hidden className="size-3.5" />}
              {state === "skipped" && <Minus aria-hidden className="size-3.5" />}
              <span className="text-muted/80 ltr-isolate" aria-hidden>
                {i + 1}
              </span>
              <span>{name}</span>
              {state !== "current" && <span className="sr-only">({t(state)})</span>}
            </>
          );
          const pill = cn(
            "inline-flex h-7 items-center gap-1.5 whitespace-nowrap rounded-full border px-3 text-xs font-medium",
            pillClass[state],
            state === "current" && "[&>span:first-of-type]:text-primary-foreground/80",
          );
          return (
            <li key={stage} className="flex shrink-0 items-center gap-1.5">
              {i > 0 && <span aria-hidden className="h-px w-3 bg-border tablet:w-5" />}
              {clickable ? (
                <Link href={hrefFor(stage)} className={pill}>
                  {content}
                </Link>
              ) : (
                <span className={pill} aria-current={state === "current" ? "step" : undefined} aria-disabled={state === "upcoming" || undefined}>
                  {content}
                </span>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
