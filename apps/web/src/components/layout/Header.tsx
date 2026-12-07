/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/Header.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec 2026 (Day 3)
 * Status: Implemented — WBS 1.3.1 (Thu 3 Dec, shared release 0.2)
 *
 * Purpose: Header: Context bar with title/stepper slot, drawer button, language switch and theme.
 *
 * Responsibilities:
 *   - Context bar with title/stepper slot, drawer button, language switch and theme.
 *   - Purpose (section 12): Context + global actions.
 *   - Variants: default, with stepper.
 *   - Appearance: 64 px, surface, bottom border.
 *   - Interaction: Drawer button, language, theme.
 *
 * Implementation Steps:
 *   1. Define the props interface for Header using types from src/contracts (no local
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
 *   - export function Header(props: HeaderProps) — named export.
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
 *   - Loading: Skeleton title.
 *   - Arabic / RTL: Actions move to left.
 *   - Accessibility: banner landmark.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - Render test for every variant of Header; RTL snapshot; keyboard interaction where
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
import { Activity, Menu } from "lucide-react";
import { cn } from "@/lib/utils";
import { LanguageSwitch } from "./LanguageSwitch";
import { ThemeSwitch } from "./ThemeSwitch";

export interface HeaderProps {
  /** Shows the menu button below 768 px (opens the navigation sheet). */
  onOpenMenu?: () => void;
  menuOpen?: boolean;
  /** Context slot, e.g. the project stepper. */
  slot?: React.ReactNode;
  /** Shows the agent activity button when given (the drawer itself is WBS 1.3.5). */
  onOpenActivity?: () => void;
  className?: string;
}

const iconButton =
  "inline-flex size-9 shrink-0 items-center justify-center rounded-md text-muted transition-colors hover:bg-accent hover:text-text";

/** 64 px context bar: menu (mobile), context slot, then activity, theme and language at the end. */
export function Header({ onOpenMenu, menuOpen, slot, onOpenActivity, className }: HeaderProps) {
  const t = useTranslations("platform");

  return (
    <header
      className={cn(
        "sticky top-0 z-30 flex h-header items-center gap-3 border-b border-border bg-surface/95 px-4 backdrop-blur-sm tablet:px-6 desktop:px-8",
        className,
      )}
    >
      {onOpenMenu && (
        <button
          type="button"
          onClick={onOpenMenu}
          aria-label={t("shell.openMenu")}
          aria-expanded={menuOpen ?? false}
          aria-haspopup="dialog"
          className={cn(iconButton, "tablet:hidden")}
        >
          <Menu aria-hidden className="size-5" />
        </button>
      )}
      <Link
        href="/dashboard"
        className="rounded-md text-lg font-bold tracking-tight text-text tablet:hidden"
      >
        {t("app.name")}
      </Link>

      <div className="min-w-0 flex-1">{slot}</div>

      <div className="flex items-center gap-1">
        {onOpenActivity && (
          <button type="button" onClick={onOpenActivity} aria-label={t("shell.activity")} className={iconButton}>
            <Activity aria-hidden className="size-5" />
          </button>
        )}
        <ThemeSwitch />
        <LanguageSwitch />
      </div>
    </header>
  );
}
