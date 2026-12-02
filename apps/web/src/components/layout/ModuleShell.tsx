/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/ModuleShell.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.4 (Day 1, shared release 0.1)
 *
 * Purpose: ModuleShell: Day-1 lightweight wrapper every module renders in before AppShell exists
 *   (shared release 0.1). Defines the props contract AppShell keeps.
 *
 * Responsibilities:
 *   - Day-1 lightweight wrapper every module renders in before AppShell exists (shared release
 *     0.1). Defines the props contract AppShell keeps.
 *   - Props: title, breadcrumbs, actions, children (exact list frozen with release 0.1 and
 *     documented here).
 *
 * Implementation Steps:
 *   1. Define the props interface for ModuleShell using types from src/contracts (no local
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
 *   - export function ModuleShell(props: ModuleShellProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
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
 *   - (none)
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *   - Render test for every variant of ModuleShell; RTL snapshot; keyboard interaction where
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
import { LanguageSwitch } from "./LanguageSwitch";

export interface Breadcrumb {
  /** Already-translated label. */
  label: string;
  /** Omit for the current page. */
  href?: string;
}

/**
 * Props contract frozen with shared release 0.1. AppShell (1.3.1) keeps the same props, so
 * pages written against ModuleShell need zero changes when the full shell lands.
 */
export interface ModuleShellProps {
  /** Page heading, already translated. */
  title: string;
  /** Optional one-line description under the heading. */
  description?: string;
  breadcrumbs?: Breadcrumb[];
  /** Page-level actions (buttons, links) shown at the end of the header row. */
  actions?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
}

export function ModuleShell({ title, description, breadcrumbs, actions, children, className }: ModuleShellProps) {
  const t = useTranslations("platform");

  return (
    <div className="min-h-dvh bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex max-w-content items-center justify-between gap-4 px-6 py-3">
          <Link href="/dashboard" className="font-display text-lg font-extrabold text-primary">
            {t("app.name")}
          </Link>
          <LanguageSwitch />
        </div>
      </header>

      <main id="content" className={cn("mx-auto max-w-content px-6 py-8", className)}>
        {breadcrumbs && breadcrumbs.length > 0 && (
          <nav aria-label={t("shell.breadcrumbs")} className="mb-4">
            <ol className="flex flex-wrap items-center gap-1 text-sm text-muted">
              {breadcrumbs.map((crumb, i) => {
                const last = i === breadcrumbs.length - 1;
                return (
                  <li key={`${crumb.label}-${i}`} className="flex items-center gap-1">
                    {crumb.href && !last ? (
                      <Link href={crumb.href} className="hover:text-text hover:underline">
                        {crumb.label}
                      </Link>
                    ) : (
                      <span aria-current={last ? "page" : undefined} className={last ? "text-text" : undefined}>
                        {crumb.label}
                      </span>
                    )}
                    {!last && <ChevronRight aria-hidden className="size-4 rtl:-scale-x-100" />}
                  </li>
                );
              })}
            </ol>
          </nav>
        )}

        <div className="mb-6 flex flex-wrap items-start justify-between gap-4">
          <div className="min-w-0">
            <h1 className="text-display">{title}</h1>
            {description && <p className="mt-1 text-muted">{description}</p>}
          </div>
          {actions && (
            <div role="group" aria-label={t("shell.actions")} className="flex flex-wrap items-center gap-2">
              {actions}
            </div>
          )}
        </div>

        {children}
      </main>
    </div>
  );
}
