/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/app/settings/page.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.6 Settings page (P0, 0.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.6 (Sat 5 Dec)
 *
 * Purpose: Language, theme and local data controls. This is the Next.js App Router page for
 *   /settings ("Settings").
 *
 * Responsibilities:
 *   - Route: /settings (page id PS). Responsible member: M1.
 *   - Entry points: Sidebar. Exit / navigation: —.
 *   - UI sections (wireframe, top to bottom): Header | Language: English | العربية | Theme: light
 *     | dark | system | Reset local demo data.
 *   - Required components: LanguageSwitch, ThemeSelect, ResetData (ConfirmDialog).
 *   - User interactions: Change preferences, reset demo data.
 *   - Data requirements — inputs: —; outputs: Preferences; mock data: —.
 *   - API endpoints: None — preferences are local (cookie for locale, localStorage for theme).
 *     Deleting project data is done from /projects (DELETE /api/projects/{id}).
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
 *   4. Lay out the wireframe regions in this order: Header → Language: English | العربية →
 *      Theme: light | dark | system → Reset local demo data.
 *   5. Wire the interactions: Change preferences, reset demo data. Navigation on completion: —.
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
 *   - Default export: the page component for /settings.
 *   - Consumes types from contracts/project.ts, contracts/agents.ts.
 *
 * Dependencies:
 *   - [WBS 1.3.6 depends on] 1.3.2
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
 *   - Resetting local demo data must confirm and must not delete server data silently.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.6] Preferences persist.
 *   - [Page spec PS] Persisted; reset confirms.
 *
 * Testing Instructions:
 *   - [WBS 1.3.6] Manual check.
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

"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { useId } from "react";
import { ArrowRight } from "lucide-react";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { Button } from "@/components/ui/button";
import { LanguageSelect, ResetLocalData, ThemeSelect } from "@/features/platform";

function Section({ id, title, description, children }: { id: string; title: string; description: string; children: React.ReactNode }) {
  return (
    <section aria-labelledby={id} className="flex flex-col gap-4 border-b border-border py-6 first:pt-0 last:border-b-0 tablet:flex-row tablet:items-start tablet:justify-between">
      <div className="flex max-w-md flex-col gap-1">
        <h2 id={id} className="text-base font-semibold">
          {title}
        </h2>
        <p className="text-sm text-muted">{description}</p>
      </div>
      <div className="shrink-0">{children}</div>
    </section>
  );
}

export default function SettingsPage() {
  const t = useTranslations("platform");
  const id = useId();

  return (
    <ModuleShell title={t("nav.settings")} description={t("settings.description")}>
      <div className="rounded-md border border-border bg-surface px-4 py-6 tablet:px-6">
        <Section id={`${id}-lang`} title={t("settings.language.title")} description={t("settings.language.description")}>
          <LanguageSelect labelledBy={`${id}-lang`} />
        </Section>
        <Section id={`${id}-theme`} title={t("settings.theme.title")} description={t("settings.theme.description")}>
          <ThemeSelect labelledBy={`${id}-theme`} />
        </Section>
        <Section id={`${id}-local`} title={t("settings.localData.title")} description={t("settings.localData.description")}>
          <ResetLocalData />
        </Section>
        <Section id={`${id}-projects`} title={t("settings.projectData.title")} description={t("settings.projectData.description")}>
          <Button asChild variant="link" className="px-0">
            <Link href="/projects">
              {t("settings.projectData.link")}
              <ArrowRight aria-hidden className="rtl:-scale-x-100" />
            </Link>
          </Button>
        </Section>
      </div>
    </ModuleShell>
  );
}
