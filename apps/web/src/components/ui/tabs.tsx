/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/ui/tabs.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 1.3.2 Shared
 *   components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Fri 4 Dec 2026 (Days 1–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — shadcn Tabs on @radix-ui/react-tabs (added for WBS 1.3.8, Sun 6 Dec)
 *
 * Purpose: Tabs: shadcn/ui primitive "Tabs" restyled with Tali'a tokens.
 *
 * Responsibilities:
 *   - shadcn/ui primitive "Tabs" restyled with Tali'a tokens.
 *   - Purpose (section 12): Switch views.
 *   - Variants: line, pill.
 *   - Appearance: Underline active.
 *   - Interaction: Arrow keys move.
 *
 * Implementation Steps:
 *   1. Generate the primitive with the shadcn CLI on Day 1 (e.g. "pnpm dlx shadcn@latest add
 *      tabs") — the CLI output replaces this placeholder; do not hand-write it.
 *   2. Restyle with tokens: radius 6 for inputs/chips, 10 for cards/tables, 12 for dialogs;
 *      focus ring visible.
 *   3. Keep Radix accessibility roles intact.
 *   4. Verify RTL rendering.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *   - shadcn/ui
 *   - Radix UI
 *   - Tailwind
 *
 * Expected Interfaces:
 *   - export function Tabs(props: TabsProps) — named export.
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
 *   - Disabled: Disabled tab muted.
 *   - Arabic / RTL: Arrow keys reversed.
 *   - Accessibility: Radix tabs roles.
 *
 * Acceptance Criteria:
 *   - [WBS 1.1.2] pnpm dev and uvicorn run on a clean clone; `docker compose up` starts web + api;
 *     CI runs lint/type-check/tests for both; pushed by 11:00.
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.1.2] Clean-clone check by another member.
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of Tabs; RTL snapshot; keyboard interaction where interactive.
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

import * as TabsPrimitive from "@radix-ui/react-tabs";
import { cva } from "class-variance-authority";
import { useLocale } from "next-intl";
import * as React from "react";
import { dirOf, resolveLocale } from "@/i18n/config";
import { cn } from "@/lib/utils";

type TabsVariant = "line" | "pill";
const TabsVariantContext = React.createContext<TabsVariant>("line");

export type TabsProps = React.ComponentPropsWithoutRef<typeof TabsPrimitive.Root> & { variant?: TabsVariant };

/** Tabs root. Direction follows the locale, so arrow keys are reversed in Arabic. */
export function Tabs({ variant = "line", dir, ...props }: TabsProps) {
  const locale = resolveLocale(useLocale());
  return (
    <TabsVariantContext.Provider value={variant}>
      <TabsPrimitive.Root dir={dir ?? dirOf(locale)} {...props} />
    </TabsVariantContext.Provider>
  );
}

const listVariants = cva("inline-flex max-w-full items-center overflow-x-auto", {
  variants: {
    variant: {
      line: "gap-4 border-b border-border",
      pill: "gap-1 rounded-lg border border-border bg-background p-1",
    },
  },
  defaultVariants: { variant: "line" },
});

export const TabsList = React.forwardRef<
  React.ElementRef<typeof TabsPrimitive.List>,
  React.ComponentPropsWithoutRef<typeof TabsPrimitive.List>
>(({ className, ...props }, ref) => {
  const variant = React.useContext(TabsVariantContext);
  return <TabsPrimitive.List ref={ref} className={cn(listVariants({ variant }), className)} {...props} />;
});
TabsList.displayName = "TabsList";

export const tabsTriggerVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap text-sm font-medium text-muted transition-colors hover:text-text disabled:pointer-events-none disabled:opacity-50 [&_svg]:size-4 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        // Underline the active tab; -mb-px lets it sit on the list border.
        line: "-mb-px border-b-2 border-transparent px-1 pb-2 pt-1 data-[state=active]:border-primary data-[state=active]:text-text",
        pill: "rounded-md px-3 py-1.5 transition-colors data-[state=active]:bg-accent data-[state=active]:text-accent-foreground data-[state=active]:shadow-card",
      },
    },
    defaultVariants: { variant: "line" },
  },
);

export const TabsTrigger = React.forwardRef<
  React.ElementRef<typeof TabsPrimitive.Trigger>,
  React.ComponentPropsWithoutRef<typeof TabsPrimitive.Trigger>
>(({ className, ...props }, ref) => {
  const variant = React.useContext(TabsVariantContext);
  return <TabsPrimitive.Trigger ref={ref} className={cn(tabsTriggerVariants({ variant }), className)} {...props} />;
});
TabsTrigger.displayName = "TabsTrigger";

export const TabsContent = React.forwardRef<
  React.ElementRef<typeof TabsPrimitive.Content>,
  React.ComponentPropsWithoutRef<typeof TabsPrimitive.Content>
>(({ className, ...props }, ref) => (
  <TabsPrimitive.Content ref={ref} className={cn("mt-4 rounded-md", className)} {...props} />
));
TabsContent.displayName = "TabsContent";

