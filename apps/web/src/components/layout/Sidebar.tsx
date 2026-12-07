/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/Sidebar.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec 2026 (Day 3)
 * Status: Implemented — WBS 1.3.1 (Thu 3 Dec, shared release 0.2)
 *
 * Purpose: Sidebar: Primary navigation: Dashboard, Projects, Watch Me Work (/automations),
 *   Settings. No login/account entries.
 *
 * Responsibilities:
 *   - Primary navigation: Dashboard, Projects, Watch Me Work (/automations), Settings. No
 *     login/account entries.
 *   - Purpose (section 12): Primary navigation.
 *   - Variants: expanded, collapsed (icons), mobile sheet.
 *   - Appearance: 264 px, primary-dark bg, white text, active item accent.
 *   - Interaction: Click navigates; collapse toggle; focus ring.
 *
 * Implementation Steps:
 *   1. Define the props interface for Sidebar using types from src/contracts (no local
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
 *   - export function Sidebar(props: SidebarProps) — named export.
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
 *   - Arabic / RTL: Docks right; icons mirrored where directional.
 *   - Accessibility: nav landmark, aria-current, Tab order.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - Render test for every variant of Sidebar; RTL snapshot; keyboard interaction where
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
import { usePathname } from "next/navigation";
import { useTranslations } from "next-intl";
import { FolderKanban, LayoutDashboard, PanelLeftClose, PanelLeftOpen, Settings, Workflow } from "lucide-react";
import { BrandLogo } from "@/components/brand";
import { cn } from "@/lib/utils";

/** Primary navigation. No login/account entries by design. */
export const navItems = [
  { key: "dashboard", href: "/dashboard", icon: LayoutDashboard },
  { key: "projects", href: "/projects", icon: FolderKanban },
  { key: "automations", href: "/automations", icon: Workflow },
  { key: "settings", href: "/settings", icon: Settings },
] as const;

/** A section is active on its own page and on every page below it (/projects/x/data → Projects). */
export function isActivePath(pathname: string | null, href: string): boolean {
  if (!pathname) return false;
  return pathname === href || pathname.startsWith(`${href}/`);
}

/**
 * - `auto`: icon rail from 768 px, full width with labels from 1024 px (the default).
 * - `collapsed`: icon rail at every width (the user collapsed it).
 * - `sheet`: full width with labels, inside the mobile sheet.
 */
export type SidebarVariant = "auto" | "collapsed" | "sheet";

export interface SidebarProps {
  variant?: SidebarVariant;
  /** Called after a link is followed (the mobile sheet closes itself with it). */
  onNavigate?: () => void;
  /** Shows the collapse/expand button (from 1024 px) when given. */
  onToggleCollapse?: () => void;
  className?: string;
}

const groups = [
  { key: "workspace", items: ["dashboard", "projects"] },
  { key: "automate", items: ["automations"] },
] as const;

export function Sidebar({ variant = "auto", onNavigate, onToggleCollapse, className }: SidebarProps) {
  const t = useTranslations("platform");
  const pathname = usePathname();

  // Labels: visible in the sheet, hidden (but still the accessible name) in the rail.
  const label = cn(
    variant === "auto" && "sr-only laptop:not-sr-only",
    variant === "collapsed" && "sr-only",
  );
  const rail = variant === "collapsed" || variant === "auto";
  const ToggleIcon = variant === "collapsed" ? PanelLeftOpen : PanelLeftClose;
  const focus = "focus-visible:outline-verdigris";

  function item(key: (typeof navItems)[number]["key"]) {
    const { href, icon: Icon } = navItems.find((n) => n.key === key)!;
    const active = isActivePath(pathname, href);
    const name = t(`nav.${key}`);
    return (
      <li key={key}>
        <Link
          href={href}
          onClick={onNavigate}
          aria-current={active ? "page" : undefined}
          title={rail ? name : undefined}
          className={cn(
            "relative flex h-10 items-center gap-3 rounded-md px-3 text-sm font-medium transition-colors duration-150",
            rail && variant === "collapsed" && "justify-center",
            variant === "auto" && "justify-center laptop:justify-start",
            active
              ? "bg-sidebar-foreground/10 text-sidebar-foreground"
              : "text-sidebar-foreground/70 hover:bg-sidebar-foreground/5 hover:text-sidebar-foreground",
            focus,
          )}
        >
          {active && <span aria-hidden className="absolute inset-y-2 start-0 w-1 rounded-full bg-verdigris" />}
          <Icon aria-hidden className={cn("size-5 shrink-0", active && "text-verdigris")} />
          <span className={label}>{name}</span>
        </Link>
      </li>
    );
  }

  return (
    <div className={cn("flex h-full flex-col bg-sidebar text-sidebar-foreground", className)}>
      <div className="flex h-header shrink-0 items-center px-4">
        <Link
          href="/dashboard"
          onClick={onNavigate}
          className={cn(
            "flex items-center gap-2.5 rounded-md text-lg font-bold tracking-tight",
            variant === "collapsed" && "mx-auto",
            variant === "auto" && "mx-auto laptop:mx-0",
            focus,
          )}
        >
          <BrandLogo variant="symbol" tone="reversed" size={32} clearSpace={false} decorative priority />
          <span className={label}>{t("app.name")}</span>
        </Link>
      </div>

      <nav aria-label={t("shell.primaryNav")} className="flex flex-1 flex-col overflow-y-auto px-3 py-4">
        {groups.map((group) => (
          <div key={group.key} className="mb-5">
            <p
              className={cn(
                "mb-2 px-3 text-[11px] font-semibold uppercase tracking-wider text-sidebar-foreground/50",
                variant === "collapsed" && "sr-only",
                variant === "auto" && "sr-only laptop:not-sr-only",
              )}
            >
              {t(`nav.groups.${group.key}`)}
            </p>
            <ul className="flex flex-col gap-1">{group.items.map(item)}</ul>
          </div>
        ))}
        <ul className="mt-auto flex flex-col gap-1 border-t border-sidebar-foreground/10 pt-3">{item("settings")}</ul>
      </nav>

      {onToggleCollapse && variant !== "sheet" && (
        <div className="hidden shrink-0 border-t border-sidebar-foreground/10 p-3 laptop:block">
          <button
            type="button"
            onClick={onToggleCollapse}
            aria-label={t(variant === "collapsed" ? "shell.expandSidebar" : "shell.collapseSidebar")}
            aria-expanded={variant !== "collapsed"}
            className={cn(
              "flex size-10 items-center justify-center rounded-md text-sidebar-foreground/70 transition-colors hover:bg-sidebar-foreground/5 hover:text-sidebar-foreground",
              focus,
            )}
          >
            <ToggleIcon aria-hidden className="size-5 rtl:-scale-x-100" />
          </button>
        </div>
      )}
    </div>
  );
}
