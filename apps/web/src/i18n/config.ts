/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/i18n/config.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.4 (Day 1, shared release 0.1)
 *
 * Purpose: next-intl configuration without locale routing: supported locales (en, ar), default
 *   locale, cookie name, and the list of message namespaces (platform, discovery, data, wmw).
 *
 * Responsibilities:
 *   - Declare locales and default.
 *   - Declare the cookie name used by LanguageSwitch.
 *   - Declare direction per locale (ar → rtl).
 *
 * Implementation Steps:
 *   1. Export constants only.
 *   2. Agree the default locale at kickoff.
 *
 * Required Technologies:
 *   - next-intl
 *
 * Expected Interfaces:
 *   - locales, defaultLocale, localeCookie, dirOf(locale)
 *
 * Dependencies:
 *   - [WBS 1.1.4 depends on] 1.1.2
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Unsupported cookie value → defaultLocale.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.1.4] Locale persistence test.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

export const locales = ["en", "ar"] as const;
export type AppLocale = (typeof locales)[number];

/** Default locale until the team decides otherwise. */
export const defaultLocale: AppLocale = "en";

/** Cookie written by LanguageSwitch and read by src/i18n/request.ts. */
export const localeCookie = "NEXT_LOCALE";

/** Message namespaces: the platform namespace plus one per module. */
export const namespaces = ["platform", "discovery", "data", "wmw"] as const;
export type Namespace = (typeof namespaces)[number];

export function isLocale(value: unknown): value is AppLocale {
  return typeof value === "string" && (locales as readonly string[]).includes(value);
}

/** Resolves any cookie value to a supported locale (unsupported → default). */
export function resolveLocale(value: unknown): AppLocale {
  return isLocale(value) ? value : defaultLocale;
}

export function dirOf(locale: AppLocale): "rtl" | "ltr" {
  return locale === "ar" ? "rtl" : "ltr";
}
