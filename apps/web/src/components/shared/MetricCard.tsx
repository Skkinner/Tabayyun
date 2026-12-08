/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/MetricCard.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: MetricCard: Key number with label, optional delta and optional Simulated badge (e.g.
 *   "71 Data quality score (prototype)").
 *
 * Responsibilities:
 *   - Key number with label, optional delta and optional Simulated badge (e.g. "71 Data quality
 *     score (prototype)").
 *   - Purpose (section 12): Key number.
 *   - Variants: plain, with delta, with Simulated badge.
 *   - Appearance: Number 26 px display font.
 *   - Interaction: Optional link.
 *
 * Implementation Steps:
 *   1. Define the props interface for MetricCard using types from src/contracts (no local
 *      re-definitions of contract types).
 *   2. Build it from shadcn/ui primitives in components/ui and design tokens (no raw hex
 *      colours, no gradients, one shadow level only on dialogs/drawer).
 *   3. Implement each listed variant and the loading / disabled / error presentations.
 *   4. Use logical CSS (ms-*, me-*, start, end) so RTL needs no overrides; mirror directional
 *      icons only.
 *   5. Take all user-visible text as props or translated keys — no hard-coded strings.
 *   6. Write a render test per variant in EN and AR.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function MetricCard(props: MetricCardProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - src/styles/tokens.css
 *   - src/components/ui primitives
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Skeleton.
 *   - Error: “—” with tooltip.
 *   - Arabic / RTL: Mirrored.
 *   - Accessibility: Number + label read together.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of MetricCard; RTL snapshot; keyboard interaction where
 *     interactive.
 *
 * Integration Notes: Released in a shared release; module owners import it from src/components and
 *   review M1 PRs that change it (≤ 15 min).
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
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";
import type * as React from "react";
import type { DataOrigin } from "@/contracts/common";
import { cn } from "@/lib/utils";
import { AiBadge } from "./AiBadge";
import { Skeleton } from "./Skeleton";

export interface MetricDelta {
  /** Already formatted, e.g. "+4" or "−2.1%". */
  value: string;
  direction: "up" | "down" | "flat";
  /** Whether this change is good news (colours it success, otherwise warning). */
  positive?: boolean;
}

export interface MetricCardProps {
  /** Already translated, e.g. "Data quality score (prototype)". */
  label: string;
  /** Already formatted number or text. Ignored while loading or on error. */
  value: React.ReactNode;
  delta?: MetricDelta;
  /** Shows the AI-generated / Simulated badge. */
  origin?: DataOrigin;
  href?: string;
  loading?: boolean;
  /** Shows "—" with an explanation instead of the value. */
  error?: boolean;
  className?: string;
}

/** Unicode isolates: keep a signed number left-to-right inside Arabic text. */
const LRI = "\u2066";
const PDI = "\u2069";

const deltaIcon = { up: ArrowUpRight, down: ArrowDownRight, flat: Minus } as const;

/** Key number with its label (read together), optional delta, honesty badge and link. */
export function MetricCard({ label, value, delta, origin, href, loading, error, className }: MetricCardProps) {
  const t = useTranslations("platform");
  if (loading) return <Skeleton variant="card" className={className} />;

  const DeltaIcon = delta ? deltaIcon[delta.direction] : null;
  const body = (
    <dl className="flex flex-col gap-1">
      <dt className="flex items-center gap-2 text-sm font-medium text-muted"><span aria-hidden className="size-1.5 shrink-0 rotate-45 bg-copper" />{label}</dt>
      <dd className="tabular font-display text-[28px] font-semibold leading-9 ltr-isolate">
        {error ? (
          <span title={t("states.unavailable")} aria-label={t("states.unavailable")}>
            —
          </span>
        ) : (
          value
        )}
      </dd>
      {delta && DeltaIcon && !error && (
        <dd
          className={cn(
            "flex items-center gap-1 text-sm",
            delta.direction === "flat" ? "text-muted" : delta.positive ? "text-success" : "text-warning",
          )}
        >
          <DeltaIcon aria-hidden className="size-4 rtl:-scale-x-100" />
          {/* Isolate only the signed value (LRI…PDI) so "+4" stays "+4" inside Arabic text. */}
          <span>{t("metric.delta", { value: `${LRI}${delta.value}${PDI}` })}</span>
        </dd>
      )}
    </dl>
  );

  return (
    <div className={cn("relative flex flex-col gap-3 rounded-lg border border-border bg-surface p-5 transition-shadow hover:shadow-[0_4px_12px_rgb(23_25_28/0.08)]", className)}>
      {origin && (
        <div className="flex">
          <AiBadge origin={origin} />
        </div>
      )}
      {href ? (
        <Link href={href} className="rounded-sm after:absolute after:inset-0 hover:[&_dt]:text-text">
          {body}
        </Link>
      ) : (
        body
      )}
    </div>
  );
}
