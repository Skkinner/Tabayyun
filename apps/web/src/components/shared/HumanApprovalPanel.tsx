/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/HumanApprovalPanel.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h); 1.2.4 Agent event bus, SSE stream, approvals
 *   API (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: HumanApprovalPanel: Renders a HumanApprovalRequest (binary, multi-option or free text)
 *   and posts the decision to POST /api/approvals/{id}/decide.
 *
 * Responsibilities:
 *   - Renders a HumanApprovalRequest (binary, multi-option or free text) and posts the decision to
 *     POST /api/approvals/{id}/decide.
 *   - Purpose (section 12): Ask the user to decide.
 *   - Variants: binary, multi-option, free text.
 *   - Appearance: Amber border panel.
 *   - Interaction: Approve/reject/answer; records decision.
 *   - Example from plan: "Does 0 in staff_on_shift mean zero staff or missing? Affects 27 rows." →
 *     Treat as missing / Keep as zero.
 *
 * Implementation Steps:
 *   1. Define the props interface for HumanApprovalPanel using types from src/contracts (no
 *      local re-definitions of contract types).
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
 *   - export function HumanApprovalPanel(props: HumanApprovalPanelProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - [WBS 1.2.4 depends on] 1.2.1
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
 *   - Loading: Button spinner.
 *   - Disabled: After decision read-only.
 *   - Error: Error if save fails.
 *   - Arabic / RTL: Mirrored.
 *   - Accessibility: Question as heading; buttons describe outcome.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *   - [WBS 1.2.4] Events appear in the stream within 1 s; approvals persist and notify the waiting
 *     module via callback.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - [WBS 1.2.4] pytest with TestClient streaming.
 *   - Render test for every variant of HumanApprovalPanel; RTL snapshot; keyboard interaction
 *     where interactive.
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
import { useId, useState } from "react";
import { CircleCheck, CircleX, MessageSquareText } from "lucide-react";
import type { HumanApprovalRequest } from "@/contracts/agents";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";

export type ApprovalDecision =
  | { status: "approved" | "rejected"; answer?: string }
  | { status: "answered"; answer: string };

export type ApprovalMode = "binary" | "options" | "text";

/**
 * Default decider: POST /api/approvals/{id}/decide (WBS 1.2.4). Returns the updated request.
 * Pages in MOCK mode pass their own `onDecide` instead.
 */
export async function postApprovalDecision(id: string, decision: ApprovalDecision): Promise<HumanApprovalRequest> {
  const base = process.env.NEXT_PUBLIC_API_BASE_URL ?? "";
  const response = await fetch(`${base}/api/approvals/${encodeURIComponent(id)}/decide`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(decision),
  });
  const body = (await response.json().catch(() => null)) as { ok?: boolean; data?: HumanApprovalRequest } | null;
  if (!response.ok || !body?.ok || !body.data) throw new Error(`decide failed (${response.status})`);
  return body.data;
}

export interface HumanApprovalPanelProps {
  request: HumanApprovalRequest;
  /** Defaults to options.length ? "options" : "binary". */
  mode?: ApprovalMode;
  /** Saves the decision; defaults to postApprovalDecision. Throw to show the error state. */
  onDecide?: (id: string, decision: ApprovalDecision) => Promise<HumanApprovalRequest | void>;
  /** Called with the updated request after a successful save. */
  onDecided?: (request: HumanApprovalRequest) => void;
  headingLevel?: 2 | 3 | 4;
  className?: string;
}

/** Asks the user to decide (amber panel). Read-only once decided. */
export function HumanApprovalPanel({
  request,
  mode,
  onDecide = postApprovalDecision,
  onDecided,
  headingLevel = 3,
  className,
}: HumanApprovalPanelProps) {
  const t = useTranslations("platform.approval");
  const answerId = useId();
  const [current, setCurrent] = useState(request);
  const [pending, setPending] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);
  const [text, setText] = useState("");
  const kind: ApprovalMode = mode ?? (request.options.length ? "options" : "binary");
  const Heading = `h${headingLevel}` as const;
  const decided = current.status !== "pending";

  async function decide(key: string, decision: ApprovalDecision) {
    setPending(key);
    setFailed(false);
    try {
      const updated = await onDecide(current.id, decision);
      const next: HumanApprovalRequest = updated ?? {
        ...current,
        status: decision.status,
        answer: decision.answer,
        decidedAt: new Date().toISOString(),
      };
      setCurrent(next);
      onDecided?.(next);
    } catch {
      setFailed(true);
    } finally {
      setPending(null);
    }
  }

  const optionLabel = (value?: string) => current.options.find((o) => o.value === value)?.label ?? value ?? "";

  return (
    <section
      aria-labelledby={`${answerId}-q`}
      className={cn(
        "flex flex-col gap-3 rounded-md border bg-surface p-4",
        decided ? "border-border" : "border-warning",
        className,
      )}
    >
      <p className="text-xs font-semibold uppercase tracking-wide text-warning">{current.title || t("title")}</p>
      <Heading id={`${answerId}-q`} className="text-base font-semibold">
        {current.question}
      </Heading>

      {decided ? (
        <p role="status" className="flex items-center gap-2 text-sm">
          {current.status === "rejected" ? (
            <CircleX aria-hidden className="size-4 text-error" />
          ) : (
            <CircleCheck aria-hidden className="size-4 text-success" />
          )}
          <span className="font-medium">{t("decided")}:</span>
          <span>
            {current.status === "answered"
              ? t("answered", { answer: optionLabel(current.answer) })
              : t(current.status === "approved" ? "approved" : "rejected")}
          </span>
        </p>
      ) : kind === "text" ? (
        <form
          className="flex flex-col gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            if (text.trim()) void decide("text", { status: "answered", answer: text.trim() });
          }}
        >
          <label htmlFor={answerId} className="text-sm font-medium">
            {t("answerLabel")}
          </label>
          <Textarea id={answerId} value={text} onChange={(e) => setText(e.target.value)} disabled={pending !== null} />
          <div>
            <Button type="submit" loading={pending === "text"} disabled={!text.trim() || pending !== null}>
              {pending !== "text" && <MessageSquareText aria-hidden />}
              {t("submit")}
            </Button>
          </div>
        </form>
      ) : (
        <div className="flex flex-wrap gap-2">
          {kind === "options"
            ? current.options.map((option, i) => (
                <Button
                  key={option.value}
                  variant={i === 0 ? "primary" : "secondary"}
                  loading={pending === option.value}
                  disabled={pending !== null}
                  onClick={() => decide(option.value, { status: "answered", answer: option.value })}
                >
                  {option.label}
                </Button>
              ))
            : (
                <>
                  <Button
                    loading={pending === "approved"}
                    disabled={pending !== null}
                    onClick={() => decide("approved", { status: "approved" })}
                  >
                    {t("approve")}
                  </Button>
                  <Button
                    variant="secondary"
                    loading={pending === "rejected"}
                    disabled={pending !== null}
                    onClick={() => decide("rejected", { status: "rejected" })}
                  >
                    {t("reject")}
                  </Button>
                </>
              )}
        </div>
      )}

      {failed && (
        <p role="alert" className="text-sm text-error">
          {t("saveFailed")}
        </p>
      )}
    </section>
  );
}
