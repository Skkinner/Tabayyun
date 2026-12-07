/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/Navbar.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: Navbar — Landing navbar with logo, AR/EN switch and "Enter workspace" button (no login
 *   link). Used on / (Landing page).
 *
 * Responsibilities:
 *   - Landing navbar with logo, AR/EN switch and "Enter workspace" button (no login link).
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define NavbarProps using types from contracts/project.ts, contracts/agents.ts; do not
 *      redefine contract types locally.
 *   2. Render: Landing navbar with logo, AR/EN switch and "Enter workspace" button (no login
 *      link).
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
 *   - export function Navbar(props: NavbarProps)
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
 *   - Component test for Navbar: renders with fixture data in EN and AR; key interactions fire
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
import { useLocale, useTranslations } from "next-intl";
import { LanguageSwitch } from "@/components/layout/LanguageSwitch";
import { ThemeSwitch } from "@/components/layout/ThemeSwitch";
import { Button } from "@/components/ui/button";
import { BrandLogo } from "@/components/brand";
import { cn } from "@/lib/utils";
import { landingSectionIds, landingSectionOrder } from "./sections";

export interface NavbarProps {
  className?: string;
}

/** Landing navbar: logo, section links, theme and AR/EN switch, Enter workspace. No login link by design. */
export function Navbar({ className }: NavbarProps) {
  const t = useTranslations("platform");
  const locale = useLocale();

  return (
    <header className={cn("sticky top-0 z-30 border-b border-border bg-surface", className)}>
      <a
        href="#content"
        className="sr-only rounded-md bg-surface px-4 py-2 text-sm font-medium text-text focus:not-sr-only focus:fixed focus:start-4 focus:top-4 focus:z-[60]"
      >
        {t("shell.skipToContent")}
      </a>
      <div className="mx-auto flex h-20 max-w-content items-center gap-8 px-4 tablet:px-6">
        <Link href="/" className="shrink-0 rounded-md">
          <span className="sr-only">{t("app.name")}</span>
          {/* Latin lockup in English, Arabic lockup in Arabic; the reversed lockup on Ink (dark).
              Below 768 px only the symbol, so the actions keep their room. */}
          <span className="hidden tablet:contents">
            <BrandLogo
              variant={locale === "ar" ? "horizontal" : "latin"}
              size={160}
              clearSpace={false}
              decorative
              priority
              className="theme-light-only"
            />
            <BrandLogo variant="horizontal" tone="reversed" size={160} clearSpace={false} decorative className="theme-dark-only" />
          </span>
          <span className="contents tablet:hidden">
            <BrandLogo variant="symbol" size={40} clearSpace={false} decorative priority className="theme-light-only" />
            <BrandLogo variant="symbol" tone="reversed" size={40} clearSpace={false} decorative className="theme-dark-only" />
          </span>
        </Link>
        <nav aria-label={t("landing.nav.label")} className="hidden laptop:block">
          <ul className="flex items-center gap-6 text-sm font-medium">
            {landingSectionOrder.map((key) => (
              <li key={key}>
                <a href={`#${landingSectionIds[key]}`} className="rounded-md text-muted transition-colors hover:text-text">
                  {t(`landing.nav.${key}`)}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <div className="ms-auto flex items-center gap-2">
          <ThemeSwitch className="hidden tablet:inline-flex" />
          <LanguageSwitch />
          <Button asChild size="sm">
            <Link href="/dashboard">{t("landing.enterWorkspace")}</Link>
          </Button>
        </div>
      </div>
    </header>
  );
}
