/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/page.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h); 1.3.8 Landing interactive preview (P1, 1.5 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Day-1 stub so / renders; full landing is 1.3.7 (Day 6)
 *
 * Purpose: Explain Tali’a to an enterprise visitor and get them into the workspace with one click.
 *   This is the Next.js App Router page for / ("Landing page").
 *
 * Responsibilities:
 *   - Route: / (page id P01). Responsible member: M1.
 *   - Entry points: Direct URL, shared link. Exit / navigation: Enter Workspace → /dashboard.
 *   - UI sections (wireframe, top to bottom): Navbar · logo · AR/EN · Enter workspace | Hero: The
 *     first week of every AI project, done by an agent. | Enter workspace | AI Project Discovery |
 *     Watch Me Work | Saudi data rules | How it works: ask → test → connect → diagnose → report |
 *     Interactive preview (tabs) | Footer.
 *   - Required components: Navbar, LanguageSwitch, Hero, FeatureBlocks (Discovery, Watch Me Work),
 *     HowItWorks (5 steps), SaudiDataSection (rules table), ProductPreview (P1), CTA, Footer.
 *   - User interactions: Switch language; scroll to sections; open preview tabs; Enter Workspace.
 *   - Data requirements — inputs: None; outputs: Navigation to dashboard; mock data: Static copy;
 *     preview fixtures.
 *   - API endpoints: None — static content. "Enter Workspace" is a plain link to /dashboard.
 *   - States: loading → Skeleton (aria-busy) and, for long AI calls, progress from the SSE stream;
 *     empty → EmptyState with a single CTA; success → content with AiBadge ("AI-generated" for
 *     origin "ai", "Simulated" for origin "simulated"); error → ErrorState with Retry mapped from
 *     ErrorCode (never a stack trace).
 *   - Arabic / English: every visible string comes from next-intl messages (no hard-coded text);
 *     Arabic is a full translation, not a mirror of English; numbers use Western digits in UI
 *     except when quoting source data.
 *   - Responsive and RTL: desktop-first 1280 px; sidebar collapses to icons at 1024 px; usable at
 *     768 px and 375 px (sidebar becomes a sheet); logical CSS only so dir="rtl" needs no
 *     overrides; charts and steppers mirror; code and media controls stay LTR.
 *   - Page file stays thin: it composes feature components exported from
 *     features/platform/index.ts and does no data fetching logic itself beyond calling the feature
 *     hooks.
 *
 * Implementation Steps:
 *   1. Create the page as a server or client component as needed (interactive pages are client
 *      components) and wrap it in the shell provided by M1 (ModuleShell until AppShell lands in
 *      shared release 0.2).
 *   2. Import the feature components for this page only from features/platform/index.ts (never
 *      from another member's feature).
 *   3. Use the feature hook(s) to load data; the hook decides mock vs API from the per-module
 *      data-source switch in lib/api.ts.
 *   4. Lay out the wireframe regions in this order: Navbar · logo · AR/EN · Enter workspace →
 *      Hero: The first week of every AI project, done by an agent. → Enter workspace → AI Project
 *      Discovery → Watch Me Work → Saudi data rules → How it works: ask → test → connect → diagnose
 *      → report → Interactive preview (tabs).
 *   5. Wire the interactions: Switch language; scroll to sections; open preview tabs; Enter
 *      Workspace. Navigation on completion: Enter Workspace → /dashboard.
 *   6. Render loading, empty, success and error states with the shared Skeleton, EmptyState and
 *      ErrorState components; show AiBadge on every AI or simulated output.
 *   7. Add EN and AR strings to the platform message namespace; verify the page in both
 *      languages and in dark mode.
 *   8. Check 1280, 1024, 768 and 375 px widths and RTL; keyboard-only navigation with visible
 *      focus; AA contrast.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - Default export: the page component for /.
 *   - Consumes types from contracts/project.ts, contracts/agents.ts.
 *
 * Dependencies:
 *   - [WBS 1.3.7 depends on] 1.3.2
 *   - [WBS 1.3.8 depends on] 1.3.7
 *   - features/platform/index.ts (components and hooks for this page)
 *   - components/layout (ModuleShell / AppShell) and components/shared (M1)
 *   - lib/api.ts data-source switch (M1, 1.3.3)
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Unknown or deleted id in the route → NOT_FOUND ErrorState with a link back to the list page.
 *   - API unavailable or slow LLM call → keep showing the last good data, show a retry, never a
 *     blank page.
 *   - Very long Arabic text, mixed Arabic/English content and RTL numbers inside LTR code blocks.
 *   - No login, register or account link anywhere on the page (out of scope by design).
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.7] Enter Workspace → /dashboard; a11y ≥ 90; full Arabic version.
 *   - [WBS 1.3.8] Keyboard accessible.
 *   - [Page spec P01] All required sections present in EN/AR; CTA visible above the fold at
 *     1280×800; a11y ≥ 90; no login link anywhere.
 *
 * Testing Instructions:
 *   - [WBS 1.3.7] Visual review EN/AR.
 *   - [WBS 1.3.8] Manual check.
 *   - Render test in EN and AR (dir="rtl") with mock data; loading, empty and error states;
 *     navigation targets.
 *
 * Integration Notes: On Day 6 the module flips from mock to API by config only. The page is linked
 *   from the sidebar / stepper (navigation owned by M1 in features/platform/navigation.ts).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import Link from "next/link";
import { useTranslations } from "next-intl";
import { LanguageSwitch } from "@/components/layout/LanguageSwitch";

// Day-1 placeholder so "/" renders; the full landing page is WBS 1.3.7 (Day 6).
export default function LandingPage() {
  const t = useTranslations("platform");
  return (
    <main className="mx-auto flex min-h-dvh max-w-content flex-col items-start justify-center gap-6 px-6">
      <div className="flex w-full items-center justify-between">
        <span className="font-display text-xl font-extrabold text-primary">{t("app.name")}</span>
        <LanguageSwitch />
      </div>
      <h1 className="text-display max-w-2xl">{t("landing.headline")}</h1>
      <Link
        href="/dashboard"
        className="rounded-md bg-primary px-5 py-2.5 font-semibold text-primary-foreground hover:bg-primary/90"
      >
        {t("landing.enterWorkspace")}
      </Link>
    </main>
  );
}
