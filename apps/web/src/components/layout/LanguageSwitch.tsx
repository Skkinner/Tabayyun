/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/layout/LanguageSwitch.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h); 1.3.1 App
 *   shell: sidebar, header, breadcrumbs, language switch (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Thu 3 Dec 2026 (Days 1–3)
 * Status: Implemented early for 1.1.4 (locale switch); styling refined in 1.3.1
 *
 * Purpose: LanguageSwitch: EN/AR toggle that sets the locale cookie, lang and dir.
 *
 * Responsibilities:
 *   - EN/AR toggle that sets the locale cookie, lang and dir.
 *   - Purpose (section 12): EN/AR.
 *   - Variants: toggle, menu.
 *   - Appearance: Two-segment control.
 *   - Interaction: Switch sets cookie, lang, dir.
 *
 * Implementation Steps:
 *   1. Define the props interface for LanguageSwitch using types from src/contracts (no local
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
 *   - export function LanguageSwitch(props: LanguageSwitchProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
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
 *   - Arabic / RTL: Labels in own language.
 *   - Accessibility: lang attribute on each label.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - Render test for every variant of LanguageSwitch; RTL snapshot; keyboard interaction where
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

import { useRouter } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import { useTransition } from "react";
import { type AppLocale, dirOf, localeCookie, resolveLocale } from "@/i18n/config";

/** Persists the locale in a cookie (no locale routes) and re-renders server components. */
export function setLocalePreference(locale: AppLocale): void {
  document.cookie = `${localeCookie}=${locale}; path=/; max-age=31536000; samesite=lax`;
  document.documentElement.lang = locale;
  document.documentElement.dir = dirOf(locale);
}

export function LanguageSwitch() {
  const t = useTranslations("platform.language");
  const locale = resolveLocale(useLocale());
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const next: AppLocale = locale === "ar" ? "en" : "ar";

  return (
    <button
      type="button"
      lang={next}
      aria-label={`${t("label")}: ${t("switchTo")}`}
      disabled={pending}
      onClick={() => {
        setLocalePreference(next);
        startTransition(() => router.refresh());
      }}
      className="h-9 rounded-md border border-border px-3 text-sm font-medium transition-colors hover:bg-accent disabled:opacity-60"
    >
      {t("switchTo")}
    </button>
  );
}
