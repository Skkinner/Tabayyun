/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/ProgressBar.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: ProgressBar: Linear or stepped completion indicator (e.g. "3 of 7 stages · 42%").
 *
 * Responsibilities:
 *   - Linear or stepped completion indicator (e.g. "3 of 7 stages · 42%").
 *   - Purpose (section 12): Completion.
 *   - Variants: linear, stepped.
 *   - Appearance: 8 px, primary fill.
 *   - Interaction: —.
 *
 * Implementation Steps:
 *   1. Define the props interface for ProgressBar using types from src/contracts (no local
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
 *   - export function ProgressBar(props: ProgressBarProps) — named export.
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
 *   - Loading: Indeterminate stripe.
 *   - Error: Error color.
 *   - Arabic / RTL: Fills from right.
 *   - Accessibility: role=progressbar + aria-valuenow.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of ProgressBar; RTL snapshot; keyboard interaction where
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

import { useTranslations } from "next-intl";
import { cn } from "@/lib/utils";

export interface ProgressBarProps {
  /** 0–100. Omit for an indeterminate bar (loading). */
  value?: number;
  /** Stepped variant: segments for "3 of 7 stages". */
  steps?: { current: number; total: number };
  tone?: "default" | "error";
  /** Accessible name; defaults to "Progress". */
  label?: string;
  /** Show the text value next to the bar ("42%" or "3 of 7 stages · 42%"). */
  showValue?: boolean;
  className?: string;
}

const clamp = (n: number) => Math.min(100, Math.max(0, n));

/** 8 px completion bar; fills from the inline start, so from the right in Arabic. */
export function ProgressBar({ value, steps, tone = "default", label, showValue, className }: ProgressBarProps) {
  const t = useTranslations("platform.progress");
  const percent =
    value !== undefined ? Math.round(clamp(value)) : steps ? Math.round((steps.current / steps.total) * 100) : undefined;
  const text =
    percent === undefined
      ? undefined
      : steps
        ? t("steps", { current: steps.current, total: steps.total, percent })
        : t("percent", { percent });
  const fill = tone === "error" ? "bg-error" : "bg-primary";

  return (
    <div className={cn("flex items-center gap-3", className)}>
      <div
        role="progressbar"
        aria-label={label ?? t("label")}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
        aria-valuetext={text}
        className="relative h-2 min-w-0 flex-1 overflow-hidden rounded-full bg-border/70"
      >
        {percent === undefined ? (
          <div className={cn("h-full w-1/3 animate-pulse rounded-full", fill)} />
        ) : steps ? (
          <div className="flex h-full gap-1">
            {Array.from({ length: steps.total }, (_, i) => (
              <div key={i} className={cn("h-full flex-1", i < steps.current ? fill : "bg-transparent")} />
            ))}
          </div>
        ) : (
          <div className={cn("h-full rounded-full transition-[width] duration-700 ease-out", fill)} style={{ width: `${percent}%` }} />
        )}
      </div>
      {showValue && text && <span className="shrink-0 text-sm text-muted">{text}</span>}
    </div>
  );
}
