/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/ErrorState.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h); 1.3.3 API client and data-source switch (P0, 1
 *   h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: ErrorState: Recoverable failure (inline or page) with message mapped from ErrorCode and
 *   a Retry that calls the service again.
 *
 * Responsibilities:
 *   - Recoverable failure (inline or page) with message mapped from ErrorCode and a Retry that
 *     calls the service again.
 *   - Purpose (section 12): Recoverable failure.
 *   - Variants: inline, page.
 *   - Appearance: Error border, message, Retry.
 *   - Interaction: Retry calls service again.
 *   - Map ErrorCode → translated message: VALIDATION, UNSUPPORTED_FILE, FILE_TOO_LARGE,
 *     UPLOAD_FAILED, NOT_FOUND, INSUFFICIENT_DATA, MISSING_TARGET, SANDBOX_FAILED, UNKNOWN.
 *
 * Implementation Steps:
 *   1. Define the props interface for ErrorState using types from src/contracts (no local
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
 *   - export function ErrorState(props: ErrorStateProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - [WBS 1.3.3 depends on] 1.2.1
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
 *   - Arabic / RTL: Mirrored.
 *   - Accessibility: role=alert.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *   - [WBS 1.3.3] Each module flips to API by config only; errors map to ErrorState.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - [WBS 1.3.3] Unit tests.
 *   - Render test for every variant of ErrorState; RTL snapshot; keyboard interaction where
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

import { useTranslations } from "next-intl";
import { CircleAlert, RotateCcw } from "lucide-react";
import type { ErrorCode } from "@/contracts/common";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export const errorCodes: readonly ErrorCode[] = [
  "VALIDATION",
  "UNSUPPORTED_FILE",
  "FILE_TOO_LARGE",
  "UPLOAD_FAILED",
  "NOT_FOUND",
  "INSUFFICIENT_DATA",
  "MISSING_TARGET",
  "SANDBOX_FAILED",
  "UNKNOWN",
];

export interface ErrorStateProps {
  /** ApiError code; mapped to a translated message (unknown codes fall back to UNKNOWN). */
  code?: ErrorCode;
  /** Overrides the mapped message (already translated). */
  message?: string;
  /** Shows "Try again"; should call the same service again. */
  onRetry?: () => void;
  retrying?: boolean;
  /** Shown small for support, e.g. ApiError.requestId. */
  requestId?: string;
  variant?: "inline" | "page";
  className?: string;
}

/** Recoverable failure with a Retry. Never shows stack traces or raw server text by default. */
export function ErrorState({
  code = "UNKNOWN",
  message,
  onRetry,
  retrying,
  requestId,
  variant = "inline",
  className,
}: ErrorStateProps) {
  const t = useTranslations("platform");
  const known = errorCodes.includes(code) ? code : "UNKNOWN";
  const text = message ?? t(`errors.${known}`);

  return (
    <div
      role="alert"
      className={cn(
        "flex gap-3 rounded-lg border border-error/40 bg-error/5",
        variant === "page" ? "flex-col items-center px-6 py-12 text-center" : "items-start px-4 py-3",
        className,
      )}
    >
      <CircleAlert aria-hidden className={cn("shrink-0 text-error", variant === "page" ? "size-8" : "mt-0.5 size-5")} />
      <div className={cn("flex min-w-0 flex-1 flex-col gap-1", variant === "page" && "items-center")}>
        {variant === "page" && <h2 className="text-lg font-semibold">{t("states.errorTitle")}</h2>}
        <p className="text-sm">{text}</p>
        {requestId && <p className="text-xs text-muted">{t("states.requestId", { id: requestId })}</p>}
      </div>
      {onRetry && (
        <Button variant="secondary" size="sm" onClick={onRetry} loading={retrying}>
          {!retrying && <RotateCcw aria-hidden />}
          {t("states.retry")}
        </Button>
      )}
    </div>
  );
}
