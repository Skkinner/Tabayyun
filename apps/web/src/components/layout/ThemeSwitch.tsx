/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/ThemeSwitch.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h); 1.3.6
 *   Settings page (P0, 0.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Sat 5 Dec 2026 (Days 3–5) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Header control implemented in WBS 1.3.1 (Thu 3 Dec); Settings ThemeSelect follows in 1.3.6
 *
 * Purpose: ThemeSwitch: Light / dark / system theme control used in the header and Settings
 *   (ThemeSelect).
 *
 * Responsibilities:
 *   - Light / dark / system theme control used in the header and Settings (ThemeSelect).
 *
 * Implementation Steps:
 *   1. Define the props interface for ThemeSwitch using types from src/contracts (no local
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
 *   - export function ThemeSwitch(props: ThemeSwitchProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.1 depends on] 1.1.4
 *   - [WBS 1.3.6 depends on] 1.3.2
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
 *   - Dark theme maps the same tokens (primary → Verdigris #3CC6B0, surface → Ink #17191C).
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *   - [WBS 1.3.6] Preferences persist.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - [WBS 1.3.6] Manual check.
 *   - Render test for every variant of ThemeSwitch; RTL snapshot; keyboard interaction where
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
import { useEffect, useState } from "react";
import { Monitor, Moon, Sun } from "lucide-react";
import {
  type ThemePreference,
  readThemePreference,
  setThemePreference,
  themeChangeEvent,
  themes,
} from "@/lib/theme";
import { cn } from "@/lib/utils";

const icons = { light: Sun, dark: Moon, system: Monitor } as const;

export interface ThemeSwitchProps {
  className?: string;
}

/** Header control: one button that cycles light → dark → system and persists the choice. */
export function ThemeSwitch({ className }: ThemeSwitchProps) {
  const t = useTranslations("platform.theme");
  // The server already applied the cookie to <html>; read it after mount to avoid a mismatch.
  const [theme, setTheme] = useState<ThemePreference>("system");
  useEffect(() => {
    setTheme(readThemePreference());
    const sync = (e: Event) => setTheme((e as CustomEvent<ThemePreference>).detail);
    window.addEventListener(themeChangeEvent, sync);
    return () => window.removeEventListener(themeChangeEvent, sync);
  }, []);

  const next = themes[(themes.indexOf(theme) + 1) % themes.length];
  const Icon = icons[theme];

  return (
    <button
      type="button"
      onClick={() => {
        setThemePreference(next);
        setTheme(next);
      }}
      aria-label={`${t("label")}: ${t(theme)}`}
      title={`${t("label")}: ${t(theme)}`}
      className={cn(
        "inline-flex size-9 items-center justify-center rounded-md text-muted transition-colors hover:bg-accent hover:text-text",
        className,
      )}
    >
      <Icon aria-hidden className="size-5" />
    </button>
  );
}
