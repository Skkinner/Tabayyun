/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/Skeleton.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: Skeleton: Loading placeholders (text, card, table); static when prefers-reduced-motion.
 *
 * Responsibilities:
 *   - Loading placeholders (text, card, table); static when prefers-reduced-motion.
 *   - Purpose (section 12): Loading placeholder.
 *   - Variants: text, card, table.
 *   - Appearance: Shimmer (static if reduced motion).
 *   - Interaction: —.
 *
 * Implementation Steps:
 *   1. Define the props interface for Skeleton using types from src/contracts (no local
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
 *   - export function Skeleton(props: SkeletonProps) — named export.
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
 *   - Accessibility: aria-busy on container.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of Skeleton; RTL snapshot; keyboard interaction where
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

export type SkeletonVariant = "block" | "text" | "card" | "table";

export interface SkeletonProps {
  variant?: SkeletonVariant;
  /** Lines for "text", rows for "table". */
  count?: number;
  className?: string;
}

const bar = "animate-pulse rounded-sm bg-border/70";

/**
 * Loading placeholder. The pulse stops under prefers-reduced-motion (globals.css), leaving a
 * static block. Screen readers hear one "Loading…" with aria-busy on the container.
 */
export function Skeleton({ variant = "block", count, className }: SkeletonProps) {
  const t = useTranslations("platform.states");
  const label = <span className="sr-only">{t("loading")}</span>;

  if (variant === "block") {
    return (
      <div role="status" aria-busy="true" className={cn(bar, "h-4 w-full", className)}>
        {label}
      </div>
    );
  }

  if (variant === "text") {
    const lines = count ?? 3;
    return (
      <div role="status" aria-busy="true" className={cn("flex flex-col gap-2", className)}>
        {Array.from({ length: lines }, (_, i) => (
          <div key={i} className={cn(bar, "h-3.5", i === lines - 1 && lines > 1 ? "w-3/5" : "w-full")} />
        ))}
        {label}
      </div>
    );
  }

  if (variant === "card") {
    return (
      <div
        role="status"
        aria-busy="true"
        className={cn("flex flex-col gap-3 rounded-md border border-border bg-surface p-4", className)}
      >
        <div className={cn(bar, "h-3.5 w-2/5")} />
        <div className={cn(bar, "h-7 w-1/3")} />
        <div className={cn(bar, "h-3 w-1/2")} />
        {label}
      </div>
    );
  }

  const rows = count ?? 5;
  return (
    <div role="status" aria-busy="true" className={cn("flex flex-col gap-2", className)}>
      <div className={cn(bar, "h-8 w-full")} />
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className={cn(bar, "h-6 w-full opacity-70")} />
      ))}
      {label}
    </div>
  );
}
