/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/tailwind.config.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 1.1.4 Design
 *   tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec 2026 (Day 1)
 * Status: Implemented — WBS 1.1.2 / 1.1.4 (Day 1)
 *
 * Purpose: Tailwind theme mapped to the CSS variables in src/styles/tokens.css (colors, radius
 *   6/10/12, spacing scale, fonts, breakpoints 375/768/1024/1280).
 *
 * Responsibilities:
 *   - Map tokens to theme colors.
 *   - Breakpoints: 1280 desktop, 1024 small laptop, 768 tablet, 375 mobile.
 *   - Content paths: src/**\/*.{ts,tsx}.
 *
 * Implementation Steps:
 *   1. Write the theme extension.
 *   2. Add tailwindcss-animate only if shadcn requires it (static under reduced motion).
 *
 * Required Technologies:
 *   - Tailwind CSS
 *
 * Expected Interfaces:
 *   - default export Config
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
 *   - Avoid physical utilities (ml-/mr-) — lint rule recommended.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
 *     CI runs lint/type-check/tests for both; pushed by 11:00.
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.1.2] Clean-clone check by another member.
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

import type { Config } from "tailwindcss";
import animate from "tailwindcss-animate";

/** Every colour resolves to a CSS variable from src/styles/tokens.css (stored as "R G B"). */
const token = (name: string) => `rgb(var(--color-${name}) / <alpha-value>)`;

const config: Config = {
  darkMode: ["selector", '[data-theme="dark"]'],
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    screens: {
      mobile: "375px",
      tablet: "768px",
      laptop: "1024px",
      desktop: "1280px",
    },
    extend: {
      colors: {
        primary: { DEFAULT: token("primary"), dark: token("primary-dark"), foreground: token("on-primary") },
        text: token("text"),
        background: token("background"),
        surface: token("surface"),
        accent: { DEFAULT: token("accent"), foreground: token("on-accent") },
        muted: token("muted"),
        border: token("border"),
        warning: token("warning"),
        error: token("error"),
        success: token("success"),
        info: token("info"),
        sidebar: { DEFAULT: token("sidebar"), foreground: token("on-sidebar") },
        ring: token("primary"),
        copper: token("copper"),
        verdigris: token("verdigris"),
      },
      spacing: {
        "sidebar": "var(--layout-sidebar)",
        "rail": "4rem",
        "header": "4rem",
      },
      maxWidth: {
        content: "var(--layout-content-max)",
      },
      borderRadius: {
        sm: "var(--radius-sm)",
        DEFAULT: "var(--radius-md)",
        md: "var(--radius-md)",
        lg: "var(--radius-lg)",
      },
      boxShadow: {
        overlay: "var(--shadow-overlay)",
        card: "var(--shadow-card)",
      },
      fontFamily: {
        display: ["var(--font-display)", "var(--font-sans)", "sans-serif"],
        sans: ["var(--font-sans)", "system-ui", "sans-serif"],
        arabic: ["var(--font-arabic)", "var(--font-sans)", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [animate],
};

export default config;
