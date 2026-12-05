/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/styles/fonts.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.4 Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.4 (Day 1, shared release 0.1)
 *
 * Purpose: next/font declarations for Bricolage Grotesque, IBM Plex Sans, IBM Plex Sans Arabic and
 *   IBM Plex Mono, exported as CSS variables.
 *
 * Responsibilities:
 *   - Subset Arabic + Latin.
 *   - Expose variable names used by globals.css.
 *
 * Implementation Steps:
 *   1. Declare each font with next/font/google (or local files if offline builds are required).
 *   2. Export a className string for <body>.
 *
 * Required Technologies:
 *   - next/font
 *
 * Expected Interfaces:
 *   - export const fontVariables: string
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
 *   - Offline CI builds — document fallback to local font files.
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

import { Bricolage_Grotesque, IBM_Plex_Mono, IBM_Plex_Sans, IBM_Plex_Sans_Arabic } from "next/font/google";

// Fonts are downloaded at build time by next/font. If an offline build is ever needed,
// switch these to next/font/local with the same `variable` names.

const display = Bricolage_Grotesque({
  subsets: ["latin"],
  weight: ["800"],
  variable: "--font-display",
  display: "swap",
});

const sans = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-sans",
  display: "swap",
});

const arabic = IBM_Plex_Sans_Arabic({
  subsets: ["arabic", "latin"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-arabic",
  display: "swap",
});

const mono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-mono",
  display: "swap",
});

/** Class names that expose the four font CSS variables; applied on <html>. */
export const fontVariables = [display.variable, sans.variable, arabic.variable, mono.variable].join(" ");
