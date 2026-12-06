/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/landing/ProductPreview.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.8 Landing interactive preview (P1, 1.5 h)
 * Priority: P1
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.8 (Sun 6 Dec). Simulated mini-previews until the module screens exist; pass screenshots to swap them in.
 *
 * Purpose: ProductPreview — P1 interactive preview: tabs with real screenshots of interview,
 *   cleaning diff and Watch Me Work timeline (keyboard accessible). Used on / (Landing page).
 *
 * Responsibilities:
 *   - P1 interactive preview: tabs with real screenshots of interview, cleaning diff and Watch Me
 *     Work timeline (keyboard accessible).
 *   - Page context (P01): Explain Tali’a to an enterprise visitor and get them into the workspace
 *     with one click.
 *
 * Implementation Steps:
 *   1. Define ProductPreviewProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: P1 interactive preview: tabs with real screenshots of interview, cleaning diff
 *      and Watch Me Work timeline (keyboard accessible).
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
 *   - export function ProductPreview(props: ProductPreviewProps)
 *
 * Dependencies:
 *   - [WBS 1.3.8 depends on] 1.3.7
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
 *   - Screenshots are taken from the real app after Day 6; until then show nothing rather than
 *     fake images.
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.8] Keyboard accessible.
 *   - [Page spec P01] All required sections present in EN/AR; CTA visible above the fold at
 *     1280×800; a11y ≥ 90; no login link anywhere.
 *
 * Testing Instructions:
 *   - [WBS 1.3.8] Manual check.
 *   - Component test for ProductPreview: renders with fixture data in EN and AR; key interactions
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

"use client";

import Image, { type StaticImageData } from "next/image";
import { useTranslations } from "next-intl";
import { Bot, MessagesSquare, MonitorPlay, Repeat, Table2, UserRound } from "lucide-react";
import { AiBadge } from "@/components/shared/AiBadge";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import { landingHeading, landingSection, landingSectionIds } from "./sections";

export const previewTabs = ["interview", "cleaning", "timeline"] as const;
export type PreviewTab = (typeof previewTabs)[number];

/** A real screenshot: a static import, or a path under /public with its intrinsic size. */
export type PreviewScreenshot = StaticImageData | { src: string; width: number; height: number };

export interface ProductPreviewProps {
  /** Real screenshots replace the simulated mini-preview of their tab once the module screens exist. */
  screenshots?: Partial<Record<PreviewTab, PreviewScreenshot>>;
  defaultTab?: PreviewTab;
  className?: string;
}

const tabIcons = { interview: MessagesSquare, cleaning: Table2, timeline: MonitorPlay } as const;
const tabRoutes = {
  interview: "/projects/demo-a/interview",
  cleaning: "/projects/demo-a/cleaning",
  timeline: "/automations/demo-b/analysis",
} as const;

/** P1 interactive preview: keyboard-accessible tabs for interview, cleaning diff and Watch Me Work timeline. */
export function ProductPreview({ screenshots, defaultTab = "interview", className }: ProductPreviewProps) {
  const t = useTranslations("platform.landing.preview");

  return (
    <section
      id={landingSectionIds.preview}
      aria-labelledby="landing-preview"
      className={cn(landingSection, "py-16", className)}
    >
      <h2 id="landing-preview" className={cn(landingHeading, "text-3xl")}>
        {t("title")}
      </h2>
      <p className="mt-2 max-w-3xl text-muted">{t("lead")}</p>

      <Tabs variant="pill" defaultValue={defaultTab} className="mt-8">
        <TabsList aria-label={t("tabsLabel")} aria-describedby="preview-keyboard-hint">
          {previewTabs.map((tab) => {
            const Icon = tabIcons[tab];
            return (
              <TabsTrigger key={tab} value={tab}>
                <Icon aria-hidden />
                {t(`tabs.${tab}`)}
              </TabsTrigger>
            );
          })}
        </TabsList>
        <p id="preview-keyboard-hint" className="sr-only">
          {t("keyboardHint")}
        </p>

        {previewTabs.map((tab) => {
          const shot = screenshots?.[tab];
          return (
            <TabsContent key={tab} value={tab}>
              <div className="overflow-hidden rounded-md border border-border bg-surface">
                <div className="flex items-center gap-3 border-b border-border bg-background px-4 py-2">
                  <span aria-hidden className="flex gap-1.5">
                    <span className="size-2.5 rounded-full bg-border" />
                    <span className="size-2.5 rounded-full bg-border" />
                    <span className="size-2.5 rounded-full bg-border" />
                  </span>
                  <code className="truncate text-xs text-muted">{tabRoutes[tab]}</code>
                  {!shot && <AiBadge origin="simulated" className="ms-auto" />}
                </div>
                {shot ? (
                  <Image src={shot} alt={t(`alt.${tab}`)} className="h-auto w-full" sizes="(min-width: 1280px) 1232px, 100vw" />
                ) : (
                  <div className="min-h-[360px] p-4 tablet:p-6">
                    {tab === "interview" && <InterviewPreview />}
                    {tab === "cleaning" && <CleaningPreview />}
                    {tab === "timeline" && <TimelinePreview />}
                  </div>
                )}
              </div>
            </TabsContent>
          );
        })}
      </Tabs>
    </section>
  );
}

function InterviewPreview() {
  const t = useTranslations("platform.landing.preview.interview");
  const messages = [
    { from: "agent", text: t("q1") },
    { from: "you", text: t("a1") },
    { from: "agent", text: t("q2") },
    { from: "you", text: t("a2") },
  ] as const;

  return (
    <div className="grid gap-6 laptop:grid-cols-[3fr_2fr]">
      <ol className="flex flex-col gap-3">
        {messages.map((m, i) => {
          const agent = m.from === "agent";
          const Icon = agent ? Bot : UserRound;
          return (
            <li key={i} className={cn("flex max-w-[85%] items-start gap-2", !agent && "flex-row-reverse self-end")}>
              <span
                aria-hidden
                className={cn(
                  "flex size-8 shrink-0 items-center justify-center rounded-full",
                  agent ? "bg-accent text-accent-foreground" : "bg-primary text-primary-foreground",
                )}
              >
                <Icon className="size-4" />
              </span>
              <div className={cn("rounded-md px-3 py-2 text-sm", agent ? "bg-background" : "bg-accent text-accent-foreground")}>
                <p className="text-xs font-semibold">{agent ? t("agent") : t("you")}</p>
                <p>{m.text}</p>
              </div>
            </li>
          );
        })}
      </ol>
      <div className="flex flex-col gap-3 self-start rounded-md border border-border bg-surface p-4">
        <p className="font-semibold">{t("statementTitle")}</p>
        <p className="text-sm">{t("statement")}</p>
        <Badge variant="warning" className="self-start">
          {t("awaiting")}
        </Badge>
      </div>
    </div>
  );
}

/** Source values quoted as data keep their original script; Arabic ones get lang="ar". */
const cleaningRows = [
  { column: "visit_date", before: "1445/12/09", after: "2024-06-15", rule: "hijri", status: "approved" },
  { column: "visits", before: "١٣٠٢", after: "1302", rule: "digits", status: "approved", beforeAr: true },
  { column: "region", before: "مكه", after: "مكة المكرمة", rule: "region", status: "approved", beforeAr: true, afterAr: true },
  { column: "hospital_name", before: "مستشفي الولاده", after: "مستشفى الولادة", rule: "letters", status: "pending", beforeAr: true, afterAr: true },
] as const;

function Value({ value, arabic, removed }: { value: string; arabic?: boolean; removed?: boolean }) {
  return (
    <span
      dir={arabic ? "rtl" : "ltr"}
      lang={arabic ? "ar" : undefined}
      className={cn(
        "inline-block rounded-sm px-1.5 py-0.5 [&:lang(ar)]:font-arabic",
        removed ? "bg-error/10 text-error line-through" : "bg-success/10 text-success",
      )}
    >
      {value}
    </span>
  );
}

function CleaningPreview() {
  const t = useTranslations("platform.landing.preview.cleaning");
  return (
    <div role="region" aria-labelledby="preview-cleaning-caption" tabIndex={0} className="overflow-x-auto rounded-sm">
      <table className="w-full min-w-[600px] border-collapse text-sm">
        <caption id="preview-cleaning-caption" className="pb-3 text-start font-semibold">
          {t("caption")}
        </caption>
        <thead className="text-muted">
          <tr>
            {(["column", "before", "after", "rule", "status"] as const).map((c) => (
              <th key={c} scope="col" className="px-3 py-2 text-start font-semibold">
                {t(`columns.${c}`)}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {cleaningRows.map((row) => (
            <tr key={row.column} className="border-t border-border">
              <th scope="row" className="px-3 py-2 text-start font-normal">
                <code>{row.column}</code>
              </th>
              <td className="px-3 py-2">
                <Value value={row.before} arabic={"beforeAr" in row} removed />
              </td>
              <td className="px-3 py-2">
                <Value value={row.after} arabic={"afterAr" in row} />
              </td>
              <td className="px-3 py-2 text-muted">{t(`rules.${row.rule}`)}</td>
              <td className="px-3 py-2">
                <Badge variant={row.status === "approved" ? "success" : "warning"}>{t(`status.${row.status}`)}</Badge>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const timelineSteps = [
  { key: "open", at: "00:04" },
  { key: "copy", at: "00:11", loop: true },
  { key: "paste", at: "00:19", loop: true },
  { key: "submit", at: "00:27", loop: true },
] as const;

function TimelinePreview() {
  const t = useTranslations("platform.landing.preview.timeline");
  return (
    <div className="flex flex-col gap-4">
      <p className="font-semibold">{t("title")}</p>
      <ol className="flex flex-col">
        {timelineSteps.map((step, index) => (
          <li key={step.key} className="relative flex gap-4 pb-5 last:pb-0">
            {index < timelineSteps.length - 1 && (
              <span aria-hidden className="absolute start-[15px] top-8 h-[calc(100%-2rem)] w-px bg-border" />
            )}
            <span
              aria-hidden
              className="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary text-sm font-semibold text-primary-foreground"
            >
              {index + 1}
            </span>
            <div className="flex flex-1 flex-wrap items-center gap-x-3 gap-y-1 pt-1">
              <span className="font-medium">{t(`steps.${step.key}`)}</span>
              <time className="ltr-isolate font-mono text-xs text-muted">{step.at}</time>
              {"loop" in step && (
                <Badge variant="info">
                  <Repeat aria-hidden />
                  {t("loop")}
                </Badge>
              )}
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}
