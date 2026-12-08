/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/EmptyState.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: EmptyState: Icon, title, one sentence and one CTA (e.g. "No projects yet — Start with a
 *   business question").
 *
 * Responsibilities:
 *   - Icon, title, one sentence and one CTA (e.g. "No projects yet — Start with a business
 *     question").
 *   - Purpose (section 12): Nothing yet.
 *   - Variants: first-time, filtered-empty, error-empty.
 *   - Appearance: Icon, title, one sentence, CTA.
 *   - Interaction: CTA.
 *
 * Implementation Steps:
 *   1. Define the props interface for EmptyState using types from src/contracts (no local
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
 *   - export function EmptyState(props: EmptyStateProps) — named export.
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
 *   - Arabic / RTL: Centered.
 *   - Accessibility: Heading level correct.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of EmptyState; RTL snapshot; keyboard interaction where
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

import type { LucideIcon } from "lucide-react";
import { Inbox, SearchX, TriangleAlert } from "lucide-react";
import type * as React from "react";
import { BrandPattern } from "@/components/brand";
import { cn } from "@/lib/utils";

export type EmptyStateVariant = "first-time" | "filtered" | "error";

const defaultIcon: Record<EmptyStateVariant, LucideIcon> = {
  "first-time": Inbox,
  filtered: SearchX,
  error: TriangleAlert,
};

export interface EmptyStateProps {
  variant?: EmptyStateVariant;
  /** Already-translated title, e.g. "No projects yet". */
  title: string;
  /** One sentence. */
  description?: string;
  /** One call to action (a Button or Link). */
  action?: React.ReactNode;
  icon?: LucideIcon;
  /** Pick the level that fits the page outline (h1 is the page title). */
  headingLevel?: 2 | 3 | 4;
  className?: string;
}

/** Nothing yet: icon, title, one sentence and one CTA, centred (also in RTL). */
export function EmptyState({
  variant = "first-time",
  title,
  description,
  action,
  icon,
  headingLevel = 2,
  className,
}: EmptyStateProps) {
  const Icon = icon ?? defaultIcon[variant];
  const Heading = `h${headingLevel}` as const;
  return (
    <div
      className={cn(
        "relative flex flex-col items-center gap-3 overflow-hidden rounded-lg border border-border bg-surface px-6 py-12 text-center",
        className,
      )}
    >
      {variant === "first-time" && <BrandPattern className="inset-x-0 top-0 h-10 border-b border-border" />}
      <span
        aria-hidden
        className={cn(
          "relative mt-4 flex size-12 items-center justify-center rounded-full",
          variant === "error" ? "bg-warning/10 text-warning" : "bg-text/5 text-text",
        )}
      >
        <Icon className="size-6" />
      </span>
      <Heading className="text-lg font-semibold">{title}</Heading>
      {description && <p className="max-w-md text-muted">{description}</p>}
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}
