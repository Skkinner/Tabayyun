/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/layout.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h); 1.3.1 App
 *   shell: sidebar, header, breadcrumbs, language switch (P0, 2 h); 5.1.1 Merge feature branches
 *   into develop (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Sun 6 Dec 2026 (Days 1–6) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: In progress — 1.1.4 done (Day 1); 1.3.1 and 5.1.1 pending
 *
 * Purpose: Root layout of the Next.js app: html/body, lang and dir from the locale cookie, fonts,
 *   theme, toaster and global providers. No authentication provider exists by design.
 *
 * Responsibilities:
 *   - Read the locale from the next-intl cookie and set <html lang dir> (ar → rtl, en → ltr).
 *   - Load the fonts from src/styles/fonts.ts (Bricolage Grotesque, IBM Plex Sans, IBM Plex Sans
 *     Arabic, IBM Plex Mono).
 *   - Import src/styles/globals.css (which imports tokens.css).
 *   - Provide NextIntlClientProvider, theme (light/dark/system) and the sonner Toaster.
 *   - On Day 6 (5.1.1) register anything module-wide that must be global, without editing module
 *     folders.
 *
 * Implementation Steps:
 *   1. Create the root layout component exporting metadata (title "Tali'a | طليعة").
 *   2. Resolve locale via src/i18n/request.ts; set lang/dir on <html>.
 *   3. Apply font CSS variables on <body>.
 *   4. Wrap children in the intl provider, theme provider and Toaster.
 *   5. Do NOT add any auth/session provider or middleware.
 *
 * Required Technologies:
 *   - Next.js 15 App Router
 *   - next-intl
 *   - next/font
 *   - sonner
 *
 * Expected Interfaces:
 *   - Default export RootLayout({ children }).
 *   - export const metadata.
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
 *   - [WBS 1.3.1 depends on] 1.1.4
 *   - [WBS 5.1.1 depends on] All module P0
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Missing or invalid locale cookie → default "en" (or "ar" if decided at kickoff).
 *   - prefers-color-scheme dark with no stored theme → dark tokens.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *   - [WBS 5.1.1] All merged by 13:00; CI green; no edits inside other members’ folders.
 *   - Locale switch flips dir and fonts and persists across reloads.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - [WBS 5.1.1] Build + both test suites after each merge.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import type { Metadata } from "next";
import { cookies } from "next/headers";
import { NextIntlClientProvider } from "next-intl";
import { getLocale, getMessages } from "next-intl/server";
import { Toaster } from "sonner";
import { dirOf, resolveLocale } from "@/i18n/config";
import { themeCookie, resolveTheme } from "@/lib/theme";
import { fontVariables } from "@/styles/fonts";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "Tabayyun | تبيُّن",
  description: "The first week of every AI project, done by an agent.",
  icons: { icon: "/brand/favicon-32.png", apple: "/brand/apple-touch-icon.png" },
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const locale = resolveLocale(await getLocale());
  const messages = await getMessages();
  const theme = resolveTheme((await cookies()).get(themeCookie)?.value);
  const dir = dirOf(locale);

  return (
    <html
      lang={locale}
      dir={dir}
      // "system" leaves data-theme unset so prefers-color-scheme decides (see tokens.css).
      data-theme={theme === "system" ? undefined : theme}
      className={fontVariables}
      suppressHydrationWarning
    >
      <body className="bg-background text-text antialiased">
        <NextIntlClientProvider locale={locale} messages={messages}>
          {children}
          <Toaster dir={dir} position={dir === "rtl" ? "bottom-left" : "bottom-right"} />
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
