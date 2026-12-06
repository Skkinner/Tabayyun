/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/format.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec): Western digits in both locales
 *
 * Purpose: Locale-aware number, date and duration formatting helpers (Western digits in UI by
 *   default; Arabic-Indic only when quoting source data).
 *
 * Responsibilities:
 *   - formatNumber, formatDate (Gregorian display), formatDuration (sec/min/h), formatPercent
 *     using next-intl formatters.
 *
 * Implementation Steps:
 *   1. Wrap next-intl useFormatter / Intl APIs.
 *   2. Force latn numbering system in both locales unless quoting source.
 *   3. Unit-test EN and AR outputs.
 *
 * Required Technologies:
 *   - next-intl
 *   - Intl
 *
 * Expected Interfaces:
 *   - formatNumber(n, opts?)
 *   - formatDate(iso, opts?)
 *   - formatDuration(seconds)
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
 *   - null/undefined values render "—".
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

import { useLocale } from "next-intl";
import { useMemo } from "react";

// UI numbers use Western digits in both languages (plan: "numbers use Western digits in UI except
// when quoting source data"), so every formatter pins the Latin numbering system.

const tag = (locale: string) => `${locale}-u-nu-latn`;

export function formatNumber(value: number, locale: string, options?: Intl.NumberFormatOptions): string {
  return new Intl.NumberFormat(tag(locale), options).format(value);
}

export function formatPercent(fraction: number, locale: string, digits = 0): string {
  return formatNumber(fraction, locale, { style: "percent", maximumFractionDigits: digits });
}

/** Gregorian date, e.g. "5 Dec 2026" / "٥ ديسمبر" with Western digits. */
export function formatDate(value: string | Date, locale: string, options: Intl.DateTimeFormatOptions = { dateStyle: "medium" }): string {
  const date = typeof value === "string" ? new Date(value) : value;
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat(tag(locale), { calendar: "gregory", ...options }).format(date);
}

/** "3 hours ago", "yesterday"… relative to `now`. */
export function formatRelative(value: string | Date, locale: string, now: Date = new Date()): string {
  const date = typeof value === "string" ? new Date(value) : value;
  if (Number.isNaN(date.getTime())) return "";
  const seconds = Math.round((date.getTime() - now.getTime()) / 1000);
  const abs = Math.abs(seconds);
  const rtf = new Intl.RelativeTimeFormat(tag(locale), { numeric: "auto" });
  if (abs < 60) return rtf.format(seconds, "second");
  if (abs < 3600) return rtf.format(Math.round(seconds / 60), "minute");
  if (abs < 86_400) return rtf.format(Math.round(seconds / 3600), "hour");
  if (abs < 30 * 86_400) return rtf.format(Math.round(seconds / 86_400), "day");
  return formatDate(date, locale);
}

/** 45 s · 12 min · 3.5 h */
export function formatDuration(seconds: number, locale: string): string {
  const unit = (value: number, u: "second" | "minute" | "hour") =>
    formatNumber(value, locale, { style: "unit", unit: u, unitDisplay: "short", maximumFractionDigits: 1 });
  if (seconds < 60) return unit(seconds, "second");
  if (seconds < 3600) return unit(seconds / 60, "minute");
  return unit(seconds / 3600, "hour");
}

/** The formatters above bound to the current next-intl locale. */
export function useFormat() {
  const locale = useLocale();
  return useMemo(
    () => ({
      number: (value: number, options?: Intl.NumberFormatOptions) => formatNumber(value, locale, options),
      percent: (fraction: number, digits?: number) => formatPercent(fraction, locale, digits),
      date: (value: string | Date, options?: Intl.DateTimeFormatOptions) => formatDate(value, locale, options),
      relative: (value: string | Date, now?: Date) => formatRelative(value, locale, now),
      duration: (seconds: number) => formatDuration(seconds, locale),
    }),
    [locale],
  );
}
