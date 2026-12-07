"use client";
// MatchReview — matches that need a person, the decided and automatic lists, and UnmatchedList (WBS 3.5.2 · Member 3).
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import type { DatasetMatch } from "@/contracts/data";

import { UnmatchedList } from "./UnmatchedList";
import { type MatchDecision, groupMatches, percent } from "./integration-utils";

const TONE: Record<DatasetMatch["status"], string> = {
  auto: "bg-success/10 text-success",
  accepted: "bg-success/10 text-success",
  needs_review: "bg-warning/10 text-warning",
  rejected: "bg-error/10 text-error",
  unmatched: "bg-text/5 text-muted",
};

function Row({ m, children }: { m: DatasetMatch; children?: ReactNode }) {
  const t = useTranslations("data.integration");
  return (
    <tr className="border-t align-top">
      <td className="p-2" dir="auto">{m.leftValue}</td>
      <td className="p-2" dir="auto">
        {m.rightValue ?? "—"} {m.rightKey && <code dir="ltr" className="text-xs text-muted">({m.rightKey})</code>}
      </td>
      <td className="p-2 tabular-nums">
        <span className="flex items-center gap-2">
          {percent(m.confidence)}
          <span aria-hidden="true" className="h-1.5 w-14 overflow-hidden rounded-full bg-border/60">
            <span className="block h-full rounded-full bg-primary" style={{ width: `${Math.round(Math.min(1, Math.max(0, m.confidence)) * 100)}%` }} />
          </span>
        </span>
      </td>
      <td className="p-2 text-xs">{t(`method.${m.method}`)}</td>
      <td className="p-2">
        <span className={`rounded px-2 py-0.5 text-xs ${TONE[m.status]}`}>{t(`status.${m.status}`)}</span>
      </td>
      <td className="p-2">{children}</td>
    </tr>
  );
}

function Table({ rows, render }: { rows: DatasetMatch[]; render?: (m: DatasetMatch) => ReactNode }) {
  const t = useTranslations("data.integration");
  return (
    <div className="overflow-x-auto rounded-lg border bg-surface">
      <table className="w-full text-sm">
        <thead className="bg-background text-xs uppercase tracking-wide text-muted">
          <tr>
            <th scope="col" className="p-2 text-start">{t("leftValue")}</th>
            <th scope="col" className="p-2 text-start">{t("rightValue")}</th>
            <th scope="col" className="p-2 text-start">{t("confidence")}</th>
            <th scope="col" className="p-2 text-start">{t("methodLabel")}</th>
            <th scope="col" className="p-2 text-start">{t("statusLabel")}</th>
            <th scope="col" className="p-2 text-start"><span className="sr-only">{t("actions")}</span></th>
          </tr>
        </thead>
        <tbody>
          {rows.map((m) => (
            <Row key={m.id} m={m}>{render?.(m)}</Row>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function MatchReview({
  matches,
  onDecide,
  disabled,
}: {
  matches: DatasetMatch[];
  onDecide: (decisions: { matchId: string; decision: MatchDecision }[]) => void;
  disabled: boolean;
}) {
  const t = useTranslations("data.integration");
  const g = groupMatches(matches);
  const buttons = (m: DatasetMatch) => (
    <div className="flex gap-1.5">
      <button type="button" disabled={disabled} onClick={() => onDecide([{ matchId: m.id, decision: "accepted" }])} className="rounded-md bg-primary px-2.5 py-1 text-xs text-primary-foreground disabled:opacity-50">
        {t("accept")}
      </button>
      <button type="button" disabled={disabled} onClick={() => onDecide([{ matchId: m.id, decision: "rejected" }])} className="rounded-md border px-2.5 py-1 text-xs disabled:opacity-50">
        {t("reject")}
      </button>
    </div>
  );
  return (
    <div className="space-y-6">
      <section className="space-y-2">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="font-semibold">{t("reviewTitle", { count: g.review.length })}</h2>
          {g.review.length > 0 && (
            <div className="flex gap-2">
              <button type="button" disabled={disabled} onClick={() => onDecide(g.review.map((m) => ({ matchId: m.id, decision: "accepted" })))} className="rounded-md border px-3 py-1 text-xs disabled:opacity-50">
                {t("acceptAll")}
              </button>
              <button type="button" disabled={disabled} onClick={() => onDecide(g.review.map((m) => ({ matchId: m.id, decision: "rejected" })))} className="rounded-md border px-3 py-1 text-xs disabled:opacity-50">
                {t("rejectAll")}
              </button>
            </div>
          )}
        </div>
        {g.review.length === 0 ? <p className="text-sm text-muted">{t("noReview")}</p> : <Table rows={g.review} render={buttons} />}
      </section>

      {g.decided.length > 0 && (
        <section className="space-y-2">
          <h2 className="font-semibold">{t("decidedTitle", { count: g.decided.length })}</h2>
          <Table rows={g.decided} />
        </section>
      )}

      <UnmatchedList matches={matches} />

      <details className="space-y-2">
        <summary className="cursor-pointer font-semibold">{t("autoTitle", { count: g.auto.length })}</summary>
        <Table rows={g.auto} />
      </details>
    </div>
  );
}
