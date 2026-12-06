/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/FeatureBlocks.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: FeatureBlocks — Cards for the two capabilities (AI Project Discovery, Watch Me Work)
 *   and Saudi data rules. Used on / (Landing page).
 *
 * Responsibilities:
 *   - Cards for the two capabilities (AI Project Discovery, Watch Me Work) and Saudi data rules.
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define FeatureBlocksProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Cards for the two capabilities (AI Project Discovery, Watch Me Work) and Saudi
 *      data rules.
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
 *   - export function FeatureBlocks(props: FeatureBlocksProps)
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
 *   - Component test for FeatureBlocks: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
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
import { Check, Compass, MonitorPlay, type LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";
import { landingHeading, landingSection, landingSectionIds } from "./sections";

export interface FeatureBlocksProps {
  className?: string;
}

interface Capability {
  key: "discovery" | "watchMeWork";
  icon: LucideIcon;
  points: string[];
}

const capabilities: Capability[] = [
  { key: "discovery", icon: Compass, points: ["interview", "data", "feasibility", "report"] },
  { key: "watchMeWork", icon: MonitorPlay, points: ["record", "analyze", "script", "approve"] },
];

/** Cards for the two capabilities: AI Project Discovery and Watch Me Work. */
export function FeatureBlocks({ className }: FeatureBlocksProps) {
  const t = useTranslations("platform.landing.capabilities");

  return (
    <section
      id={landingSectionIds.capabilities}
      aria-labelledby="landing-capabilities"
      className={cn(landingSection, "py-16", className)}
    >
      <h2 id="landing-capabilities" className={cn(landingHeading, "text-3xl")}>
        {t("title")}
      </h2>
      <div className="mt-8 grid gap-6 laptop:grid-cols-2">
        {capabilities.map(({ key, icon: Icon, points }) => (
          <article
            key={key}
            aria-labelledby={`capability-${key}`}
            className="flex flex-col gap-4 rounded-md border border-border bg-surface p-6"
          >
            <span className="flex size-11 items-center justify-center rounded-md bg-accent text-accent-foreground">
              <Icon aria-hidden className="size-6" />
            </span>
            <div>
              <h3 id={`capability-${key}`} className="text-xl font-semibold">
                {t(`${key}.title`)}
              </h3>
              <p className="mt-1 text-muted">{t(`${key}.body`)}</p>
            </div>
            <ul className="flex flex-col gap-3">
              {points.map((point) => (
                <li key={point} className="flex items-start gap-3 text-sm">
                  <Check aria-hidden className="mt-1 size-4 shrink-0 text-primary" />
                  <span>{t(`${key}.points.${point}`)}</span>
                </li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    </section>
  );
}
