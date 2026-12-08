/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/Hero.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: Hero — Hero: "The first week of every AI project, done by an agent." with the Enter
 *   Workspace CTA visible above the fold at 1280×800. Used on / (Landing page).
 *
 * Responsibilities:
 *   - Hero: "The first week of every AI project, done by an agent." with the Enter Workspace CTA
 *     visible above the fold at 1280×800.
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define HeroProps using types from contracts/project.ts, contracts/agents.ts; do not
 *      redefine contract types locally.
 *   2. Render: Hero: "The first week of every AI project, done by an agent." with the Enter
 *      Workspace CTA visible above the fold at 1280×800.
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
 *   - export function Hero(props: HeroProps)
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
 *   - Component test for Hero: renders with fixture data in EN and AR; key interactions fire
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

import Link from "next/link";
import { useTranslations } from "next-intl";
import { ArrowRight, CircleCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { BrandLogo, BrandPattern } from "@/components/brand";
import { cn } from "@/lib/utils";
import { landingHeading, landingSection, landingSectionIds } from "./sections";

export interface HeroProps {
  className?: string;
}

const weekOne = ["interview", "data", "cleaning", "feasibility", "report"] as const;

/** Hero: headline, lead and the Enter workspace CTA, visible above the fold at 1280×800. */
export function Hero({ className }: HeroProps) {
  const t = useTranslations("platform.landing");

  return (
    <section
      aria-labelledby="hero-title"
      className={cn("relative isolate overflow-hidden bg-sidebar text-sidebar-foreground", className)}
    >
      {/* Brand pattern on the end side only, never behind the headline. */}
      <BrandPattern tone="dark" className="inset-y-0 end-0 -z-10 hidden w-2/5 opacity-40 laptop:block" />
      <div className={cn(landingSection, "grid items-center gap-12 py-16 laptop:grid-cols-[3fr_2fr] laptop:py-24")}>
        <div className="flex flex-col items-start gap-6 duration-500 animate-in fade-in slide-in-from-bottom-2">
          <BrandLogo variant="horizontal" tone="reversed" size={200} clearSpace={false} priority className="-ms-1" />
          <p className="flex items-center gap-2 text-sm font-semibold text-copper">
            <span aria-hidden className="size-1.5 rotate-45 bg-copper" />
            {t("hero.eyebrow")}
          </p>
          <h1
            id="hero-title"
            className={cn(landingHeading, "max-w-3xl text-4xl leading-tight tablet:text-5xl tablet:leading-tight")}
          >
            {t("headline")}
          </h1>
          <p className="max-w-2xl text-lg text-sidebar-foreground/75">{t("hero.lead")}</p>
          <div className="flex flex-wrap items-center gap-3">
            <Button asChild size="lg" className="bg-verdigris text-sidebar hover:bg-verdigris/90">
              <Link href="/dashboard">
                {t("enterWorkspace")}
                <ArrowRight aria-hidden className="rtl:-scale-x-100" />
              </Link>
            </Button>
            <Button
              asChild
              size="lg"
              variant="secondary"
              className="border-sidebar-foreground/25 bg-transparent text-sidebar-foreground shadow-none hover:border-sidebar-foreground/50 hover:bg-sidebar-foreground/10"
            >
              <a href={`#${landingSectionIds.howItWorks}`}>{t("hero.secondary")}</a>
            </Button>
          </div>
          <p className="text-sm text-sidebar-foreground/60">{t("hero.noAccount")}</p>
        </div>

        <div className="rounded-xl border border-border bg-surface p-6 text-text shadow-overlay duration-700 animate-in fade-in slide-in-from-bottom-4">
          <p className="font-semibold">{t("hero.previewTitle")}</p>
          <ol className="mt-4 flex flex-col gap-3">
            {weekOne.map((key) => (
              <li key={key} className="flex items-start gap-3 rounded-md border border-border bg-background px-4 py-3">
                <CircleCheck aria-hidden className="mt-0.5 size-5 shrink-0 text-success" />
                <span className="text-sm font-medium">{t(`hero.previewItems.${key}`)}</span>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
