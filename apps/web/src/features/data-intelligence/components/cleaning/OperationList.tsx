"use client";
// OperationList — every cleaning operation with its decision (WBS 3.4.2 · Member 3).
// Deterministic operations can be approved all at once; ambiguous ones show their question and
// are decided one by one.
import { useLocale, useTranslations } from "next-intl";

import type { CleaningOperation, CleaningResult } from "@/contracts/data";

import { formatNumber } from "../quality/quality-utils";
import { type Decision, canUndo, orderOperations, questionParams } from "./cleaning-utils";

const TONE: Record<Decision, string> = {
  pending: "bg-muted text-muted-foreground",
  approved: "bg-emerald-100 text-emerald-900",
  rejected: "bg-red-100 text-red-900",
};

export function OperationList({
  result,
  selected,
  onSelect,
  onDecide,
  disabled,
}: {
  result: CleaningResult;
  selected?: string;
  onSelect: (id: string) => void;
  onDecide: (id: string, decision: Decision) => void;
  disabled: boolean;
}) {
  const t = useTranslations("data.cleaning");
  const locale = useLocale();
  return (
    <ul className="space-y-2" aria-label={t("operations")}>
      {orderOperations(result.operations).map((op: CleaningOperation) => (
        <li
          key={op.id}
          className={`space-y-2 rounded-lg border p-3 ${selected === op.id ? "border-primary" : ""} ${op.kind === "ambiguous" ? "bg-amber-50/40" : ""}`}
        >
          <div className="flex flex-wrap items-start justify-between gap-2">
            <button type="button" className="text-start" aria-pressed={selected === op.id} onClick={() => onSelect(op.id)}>
              <span className="block text-sm font-medium">{t(`rules.${op.rule}`)}</span>
              <span className="block text-xs text-muted-foreground">
                <code dir="ltr">{op.rule}</code> · {t("cells", { count: formatNumber(op.affectedCells, locale) })}
              </span>
            </button>
            <div className="flex items-center gap-1.5">
              <span className={`rounded px-2 py-0.5 text-xs ${op.kind === "ambiguous" ? "bg-amber-100 text-amber-900" : "bg-sky-100 text-sky-900"}`}>
                {t(`kind.${op.kind}`)}
              </span>
              <span className={`rounded px-2 py-0.5 text-xs ${TONE[op.decision]}`}>{t(`decision.${op.decision}`)}</span>
            </div>
          </div>
          {op.question && (
            <p className="rounded bg-amber-100/60 p-2 text-xs" dir="auto">
              {(() => {
                const q = questionParams(op, result.changes);
                return q ? t(`questions.${q.key}`, { columns: q.columns, sample: q.sample, count: q.count }) : op.question;
              })()}
            </p>
          )}
          <div className="flex flex-wrap gap-2 text-sm">
            {op.decision === "pending" ? (
              <>
                <button type="button" disabled={disabled} onClick={() => onDecide(op.id, "approved")} className="rounded-md bg-primary px-3 py-1 text-primary-foreground disabled:opacity-50">
                  {t("approve")}
                </button>
                <button type="button" disabled={disabled} onClick={() => onDecide(op.id, "rejected")} className="rounded-md border px-3 py-1 disabled:opacity-50">
                  {t("reject")}
                </button>
              </>
            ) : (
              canUndo(op, result.history) && (
                <button type="button" disabled={disabled} onClick={() => onDecide(op.id, "pending")} className="underline disabled:opacity-50">
                  {t("undo")}
                </button>
              )
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}
