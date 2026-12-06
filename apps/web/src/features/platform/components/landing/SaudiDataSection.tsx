/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/SaudiDataSection.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: SaudiDataSection — Table of Saudi data rules (Hijri/Gregorian, Arabic-Indic digits,
 *   region spellings, total rows, Arabic letter variants, PII masking). Used on / (Landing page).
 *
 * Responsibilities:
 *   - Table of Saudi data rules (Hijri/Gregorian, Arabic-Indic digits, region spellings, total
 *     rows, Arabic letter variants, PII masking).
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define SaudiDataSectionProps using types from contracts/project.ts, contracts/agents.ts;
 *      do not redefine contract types locally.
 *   2. Render: Table of Saudi data rules (Hijri/Gregorian, Arabic-Indic digits, region
 *      spellings, total rows, Arabic letter variants, PII masking).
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
 *   - export function SaudiDataSection(props: SaudiDataSectionProps)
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
 *   - Component test for SaudiDataSection: renders with fixture data in EN and AR; key
 *     interactions fire callbacks.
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
import { cn } from "@/lib/utils";
import { landingHeading, landingSection, landingSectionIds } from "./sections";

export interface SaudiDataSectionProps {
  className?: string;
}

/** A quoted source value; Arabic ones carry lang="ar" so they get the Arabic font and are read correctly. */
interface SampleValue {
  value: string;
  lang?: "ar";
}

/** Example values quote source data, so they keep their original script and digits. */
interface SaudiRule {
  key: "hijri" | "digits" | "regions" | "totals" | "letters" | "pii";
  before: SampleValue[];
  after: SampleValue[];
  /** Translated outcome shown under (or instead of) the example values. */
  note?: boolean;
}

const arabic = (value: string): SampleValue => ({ value, lang: "ar" });
const plain = (value: string): SampleValue => ({ value });

export const saudiRules: SaudiRule[] = [
  { key: "hijri", before: [plain("1445/12/09")], after: [plain("2024-06-15")] },
  { key: "digits", before: [arabic("١٣٠٢")], after: [plain("1302")] },
  { key: "regions", before: [arabic("مكه"), plain("Mecca"), plain("Makka")], after: [arabic("مكة المكرمة")] },
  { key: "totals", before: [arabic("المجموع")], after: [], note: true },
  { key: "letters", before: [arabic("مستشفي الولاده")], after: [arabic("مستشفى الولادة")] },
  {
    key: "pii",
    before: [plain("1023456789"), plain("+966 55 123 4567")],
    after: [plain("10••••••89"), plain("+966 55 ••• ••67")],
    note: true,
  },
];

function Samples({ values }: { values: SampleValue[] }) {
  if (values.length === 0) return null;
  return (
    <span className="flex flex-wrap gap-1.5">
      {values.map(({ value, lang }) => (
        <span
          key={value}
          dir={lang === "ar" ? "rtl" : "ltr"}
          lang={lang}
          className="inline-block rounded-sm bg-accent px-2 py-0.5 text-sm font-medium text-accent-foreground [&:lang(ar)]:font-arabic"
        >
          {value}
        </span>
      ))}
    </span>
  );
}

/** Table of Saudi data rules: Hijri dates, digits, regions, total rows, letter variants, PII. */
export function SaudiDataSection({ className }: SaudiDataSectionProps) {
  const t = useTranslations("platform.landing.saudiData");

  return (
    <section
      id={landingSectionIds.saudiData}
      aria-labelledby="landing-saudi"
      className={cn(landingSection, "py-16", className)}
    >
      <h2 id="landing-saudi" className={cn(landingHeading, "text-3xl")}>
        {t("title")}
      </h2>
      <p className="mt-2 max-w-3xl text-muted">{t("lead")}</p>
      <p className="mt-2 text-xs text-muted tablet:hidden">{t("scrollHint")}</p>
      <div
        role="region"
        aria-labelledby="saudi-rules-caption"
        tabIndex={0}
        className="mt-6 overflow-x-auto rounded-md border border-border bg-surface"
      >
        <table className="w-full min-w-[560px] border-collapse text-start text-sm">
          <caption id="saudi-rules-caption" className="sr-only">
            {t("tableCaption")}
          </caption>
          <thead className="bg-background text-muted">
            <tr>
              <th scope="col" className="px-4 py-3 text-start font-semibold">{t("columns.rule")}</th>
              <th scope="col" className="px-4 py-3 text-start font-semibold">{t("columns.before")}</th>
              <th scope="col" className="px-4 py-3 text-start font-semibold">{t("columns.after")}</th>
            </tr>
          </thead>
          <tbody>
            {saudiRules.map((rule) => (
              <tr key={rule.key} className="border-t border-border align-top">
                <th scope="row" className="px-4 py-3 text-start font-medium">{t(`rules.${rule.key}`)}</th>
                <td className="px-4 py-3">
                  <Samples values={rule.before} />
                </td>
                <td className="px-4 py-3">
                  <div className="flex flex-col items-start gap-1">
                    <Samples values={rule.after} />
                    {rule.note && <span className="text-muted">{t(`after.${rule.key as "totals" | "pii"}`)}</span>}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
