/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/HowItWorks.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: HowItWorks — Five-step explanation: ask → test → connect → diagnose → report. Used on /
 *   (Landing page).
 *
 * Responsibilities:
 *   - Five-step explanation: ask → test → connect → diagnose → report.
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define HowItWorksProps using types from contracts/project.ts, contracts/agents.ts; do not
 *      redefine contract types locally.
 *   2. Render: Five-step explanation: ask → test → connect → diagnose → report.
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "platform" next-intl namespace (features/platform/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/platform/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function HowItWorks(props: HowItWorksProps)
 *
 * Dependencies:
 *   - [WBS 1.3.7 depends on] 1.3.2
 *   - features/platform/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.7] Enter Workspace → /dashboard; a11y ≥ 90; full Arabic version.
 *   - [Page spec P01] All required sections present in EN/AR; CTA visible above the fold at
 *     1280×800; a11y ≥ 90; no login link anywhere.
 *
 * Testing Instructions:
 *   - [WBS 1.3.7] Visual review EN/AR.
 *   - Component test for HowItWorks: renders with fixture data in EN and AR; key interactions fire
 *     callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { useTranslations } from "next-intl";
import { ArrowRight } from "lucide-react";
import { cn } from "@/lib/utils";
import { landingHeading, landingSection, landingSectionIds } from "./sections";

export interface HowItWorksProps {
  className?: string;
}

export const howItWorksSteps = ["ask", "test", "connect", "diagnose", "report"] as const;

/** Five steps: ask → test → connect → diagnose → report. Arrows mirror in RTL. */
export function HowItWorks({ className }: HowItWorksProps) {
  const t = useTranslations("platform.landing.howItWorks");

  return (
    <section
      id={landingSectionIds.howItWorks}
      aria-labelledby="landing-how"
      className={cn("scroll-mt-20 border-y border-border bg-surface py-16", className)}
    >
      <div className={landingSection}>
        <h2 id="landing-how" className={cn(landingHeading, "text-3xl")}>
          {t("title")}
        </h2>
        <p className="mt-2 text-muted">{t("lead")}</p>
        <ol className="mt-10 grid gap-6 tablet:grid-cols-2 laptop:grid-cols-5">
          {howItWorksSteps.map((step, index) => (
            <li key={step} className="flex flex-col gap-3">
              <div className="flex items-center gap-3">
                <span
                  aria-hidden
                  className="flex size-10 shrink-0 items-center justify-center rounded-full bg-primary font-semibold text-primary-foreground"
                >
                  {index + 1}
                </span>
                {index < howItWorksSteps.length - 1 && (
                  <ArrowRight aria-hidden className="hidden size-5 text-muted laptop:block rtl:-scale-x-100" />
                )}
              </div>
              <h3 className="text-lg font-semibold">{t(`steps.${step}.title`)}</h3>
              <p className="text-sm text-muted">{t(`steps.${step}.body`)}</p>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
