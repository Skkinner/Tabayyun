/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/ui/sheet.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.1.2 Monorepo scaffold: web, api, Docker Compose, CI (P0, 3.5 h); 1.3.2 Shared
 *   components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Fri 4 Dec 2026 (Days 1–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3); shadcn new-york source on Radix, restyled with tokens
 *
 * Purpose: Sheet: shadcn/ui primitive "Sheet" restyled with Tali'a tokens.
 *
 * Responsibilities:
 *   - shadcn/ui primitive "Sheet" restyled with Tali'a tokens.
 *
 * Implementation Steps:
 *   1. Generate the primitive with the shadcn CLI on Day 1 (e.g. "pnpm dlx shadcn@latest add
 *      sheet") — the CLI output replaces this placeholder; do not hand-write it.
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
 *   - export function Sheet(props: SheetProps) — named export.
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
 *   - (none)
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
 *   - Render test for every variant of Sheet; RTL snapshot; keyboard interaction where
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

import * as DialogPrimitive from "@radix-ui/react-dialog";
import * as React from "react";
import { cn } from "@/lib/utils";
import { DialogOverlay } from "./dialog";

export const Sheet = DialogPrimitive.Root;
export const SheetTrigger = DialogPrimitive.Trigger;
export const SheetClose = DialogPrimitive.Close;
export const SheetTitle = DialogPrimitive.Title;
export const SheetDescription = DialogPrimitive.Description;

/** Logical sides: "start" is left in English and right in Arabic, "end" the opposite. */
export type SheetSide = "start" | "end";

const sideClasses: Record<SheetSide, string> = {
  start:
    "start-0 border-e data-[state=open]:ltr:slide-in-from-left data-[state=open]:rtl:slide-in-from-right",
  end: "end-0 border-s data-[state=open]:ltr:slide-in-from-right data-[state=open]:rtl:slide-in-from-left",
};

export interface SheetContentProps extends React.ComponentPropsWithoutRef<typeof DialogPrimitive.Content> {
  side?: SheetSide;
}

/** Edge panel (e.g. the 420 px agent drawer). Radix traps focus, closes on Escape, restores focus. */
export const SheetContent = React.forwardRef<React.ComponentRef<typeof DialogPrimitive.Content>, SheetContentProps>(
  ({ side = "end", className, children, ...props }, ref) => (
    <DialogPrimitive.Portal>
      <DialogOverlay />
      <DialogPrimitive.Content
        ref={ref}
        className={cn(
          "fixed inset-y-0 z-50 flex w-full max-w-[420px] flex-col border-border bg-surface text-text shadow-overlay data-[state=open]:animate-in",
          sideClasses[side],
          className,
        )}
        {...props}
      >
        {children}
      </DialogPrimitive.Content>
    </DialogPrimitive.Portal>
  ),
);
SheetContent.displayName = "SheetContent";
