/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/Breadcrumbs.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec 2026 (Day 3)
 * Status: Implemented — WBS 1.3.1 (Thu 3 Dec, shared release 0.2)
 *
 * Purpose: Breadcrumbs: Location within a project or workflow (2–4 levels).
 *
 * Responsibilities:
 *   - Location within a project or workflow (2–4 levels).
 *   - Purpose (section 12): Location in project.
 *   - Variants: 2–4 levels.
 *   - Appearance: Muted text, chevrons.
 *   - Interaction: Links to parents.
 *
 * Implementation Steps:
 *   1. Define the props interface for Breadcrumbs using types from src/contracts (no local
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
 *   - export function Breadcrumbs(props: BreadcrumbsProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.1 depends on] 1.1.4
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
 *   - Disabled: Last item not a link.
 *   - Arabic / RTL: Chevron points left.
 *   - Accessibility: nav aria-label="Breadcrumb".
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - Render test for every variant of Breadcrumbs; RTL snapshot; keyboard interaction where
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

import Link from "next/link";
import { useTranslations } from "next-intl";
import { ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";

export interface Breadcrumb {
  /** Already-translated label. */
  label: string;
  /** Omit for the current page (the last item is never a link). */
  href?: string;
}

export interface BreadcrumbsProps {
  items: Breadcrumb[];
  className?: string;
}

/** Location within a project or workflow (2–4 levels). The chevron mirrors in RTL. */
export function Breadcrumbs({ items, className }: BreadcrumbsProps) {
  const t = useTranslations("platform.shell");
  if (items.length === 0) return null;

  return (
    <nav aria-label={t("breadcrumbs")} className={className}>
      <ol className="flex flex-wrap items-center gap-1 text-sm text-muted">
        {items.map((crumb, i) => {
          const last = i === items.length - 1;
          return (
            <li key={`${crumb.label}-${i}`} className="flex items-center gap-1">
              {crumb.href && !last ? (
                <Link href={crumb.href} className="rounded-md transition-colors hover:text-text">
                  {crumb.label}
                </Link>
              ) : (
                <span aria-current={last ? "page" : undefined} className={cn(last && "font-medium text-text")}>
                  {crumb.label}
                </span>
              )}
              {!last && <ChevronRight aria-hidden className="size-4 shrink-0 rtl:-scale-x-100" />}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
