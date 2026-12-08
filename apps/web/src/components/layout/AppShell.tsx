/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/AppShell.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec 2026 (Day 3)
 * Status: Implemented — WBS 1.3.1 (Thu 3 Dec, shared release 0.2)
 *
 * Purpose: AppShell: Final application shell (sidebar + header + breadcrumbs + content max 1280
 *   px). Same props as ModuleShell so swapping needs zero module changes.
 *
 * Responsibilities:
 *   - Final application shell (sidebar + header + breadcrumbs + content max 1280 px). Same props
 *     as ModuleShell so swapping needs zero module changes.
 *
 * Implementation Steps:
 *   1. Define the props interface for AppShell using types from src/contracts (no local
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
 *   - export function AppShell(props: AppShellProps) — named export.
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
 *   - (none)
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - Render test for every variant of AppShell; RTL snapshot; keyboard interaction where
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

import { usePathname } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useMemo, useState } from "react";
import { AgentActivityDrawer } from "@/components/shared/AgentActivityDrawer";
import { type ActivityScope, activityScopeFromPath } from "@/lib/routes";
import { cn } from "@/lib/utils";
import { type Breadcrumb, Breadcrumbs } from "./Breadcrumbs";
import { Header } from "./Header";
import { MobileNav } from "./MobileNav";
import { Sidebar } from "./Sidebar";

/**
 * Same props as ModuleShell (frozen with release 0.1) plus optional extras, so pages written
 * against ModuleShell render in the full shell with zero changes.
 */
export interface AppShellProps {
  /** Page heading, already translated. Leave out when the page renders its own h1. */
  title?: string;
  /** Optional one-line description under the heading. */
  description?: string;
  breadcrumbs?: Breadcrumb[];
  /** Page-level actions (buttons, links) shown at the end of the heading row. */
  actions?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
  /** Optional context in the header bar (e.g. the project stepper). */
  headerSlot?: React.ReactNode;
  /** Scope of the agent activity drawer; defaults to the project or workflow in the URL. */
  activityScope?: ActivityScope;
}

export const sidebarCollapsedKey = "talia-sidebar-collapsed";

/** The user's collapse choice (from 1024 px), remembered in localStorage. */
function useSidebarCollapsed(): [boolean, () => void] {
  const [collapsed, setCollapsed] = useState(false);
  useEffect(() => {
    try {
      setCollapsed(window.localStorage.getItem(sidebarCollapsedKey) === "1");
    } catch {
      // Storage blocked (private mode): keep the default.
    }
  }, []);
  const toggle = useCallback(() => {
    setCollapsed((value) => {
      try {
        window.localStorage.setItem(sidebarCollapsedKey, value ? "0" : "1");
      } catch {
        // Not persisted; the toggle still works for this page view.
      }
      return !value;
    });
  }, []);
  return [collapsed, toggle];
}

/**
 * Sidebar + 64 px header + breadcrumbs + content (max 1280 px).
 * ≥ 1024 px: 264 px sidebar (collapsible to an icon rail) · 768–1023 px: icon rail ·
 * < 768 px: no sidebar, a menu button opens the navigation sheet. Logical properties throughout,
 * so in Arabic the sidebar docks right and the layout mirrors with no overrides.
 */
export function AppShell({
  title,
  description,
  breadcrumbs,
  actions,
  children,
  className,
  headerSlot,
  activityScope,
}: AppShellProps) {
  const t = useTranslations("platform.shell");
  const pathname = usePathname();
  const [collapsed, toggleCollapsed] = useSidebarCollapsed();
  const [menuOpen, setMenuOpen] = useState(false);
  const openMenu = useCallback(() => setMenuOpen(true), []);
  const closeMenu = useCallback(() => setMenuOpen(false), []);
  const [activityOpen, setActivityOpen] = useState(false);
  const openActivity = useCallback(() => setActivityOpen(true), []);
  const pathScope = useMemo(() => activityScopeFromPath(pathname), [pathname]);

  useEffect(() => {
    setMenuOpen(false);
    setActivityOpen(false);
  }, [pathname]);

  return (
    <div className="min-h-dvh bg-background">
      <a
        href="#content"
        className="sr-only rounded-md bg-surface px-4 py-2 text-sm font-medium text-text shadow-overlay focus:not-sr-only focus:fixed focus:start-4 focus:top-4 focus:z-[60]"
      >
        {t("skipToContent")}
      </a>

      <aside
        className={cn(
          "fixed inset-y-0 start-0 z-40 hidden border-e border-sidebar-foreground/10 tablet:block",
          collapsed ? "w-rail" : "w-rail laptop:w-sidebar",
        )}
      >
        <Sidebar variant={collapsed ? "collapsed" : "auto"} onToggleCollapse={toggleCollapsed} />
      </aside>
      <MobileNav open={menuOpen} onClose={closeMenu} />

      <div className={cn("flex min-h-dvh flex-col", collapsed ? "tablet:ms-rail" : "tablet:ms-rail laptop:ms-sidebar")}>
        <Header onOpenMenu={openMenu} menuOpen={menuOpen} slot={headerSlot} onOpenActivity={openActivity} />

        <main
          id="content"
          tabIndex={-1}
          className={cn("mx-auto w-full max-w-content flex-1 px-4 py-6 duration-300 animate-in fade-in slide-in-from-bottom-1 focus:outline-none tablet:px-6 tablet:py-8 desktop:px-8", className)}
        >
          {breadcrumbs && <Breadcrumbs items={breadcrumbs} className="mb-4" />}

          {title && (
            <div className="mb-6">
              <div className="flex flex-wrap items-end justify-between gap-4">
                <div className="min-w-0">
                  <h1 className="text-display">{title}</h1>
                  {description && <p className="mt-1.5 max-w-prose text-muted">{description}</p>}
                </div>
                {actions && (
                  <div role="group" aria-label={t("actions")} className="flex flex-wrap items-center gap-2">
                    {actions}
                  </div>
                )}
              </div>
              <div aria-hidden className="mt-5 flex items-center gap-1.5">
                <span className="h-px flex-1 bg-border" />
                <span className="size-1.5 rotate-45 bg-copper" />
                <span className="size-1.5 rotate-45 bg-copper" />
              </div>
            </div>
          )}

          {children}
        </main>
      </div>

      <AgentActivityDrawer open={activityOpen} onOpenChange={setActivityOpen} scope={activityScope ?? pathScope} />
    </div>
  );
}
