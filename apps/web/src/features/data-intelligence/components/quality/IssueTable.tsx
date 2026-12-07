"use client";
// IssueTable — issues with a severity filter and the recommended fix (WBS 3.3.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";

import type { DataQualityIssue } from "@/contracts/data";

import { SEVERITIES, type SeverityFilter, countBySeverity, filterIssues, formatNumber } from "./quality-utils";

/** Example the API sends for row-level issues (duplicates, totals without a label). */
const WHOLE_ROW = "(whole row)";

const TONE: Record<DataQualityIssue["severity"], string> = {
  critical: "bg-error/10 text-error",
  high: "bg-warning/10 text-warning",
  medium: "bg-info/10 text-info",
  low: "bg-text/5 text-muted",
};

export function IssueTable({ issues }: { issues: DataQualityIssue[] }) {
  const t = useTranslations("data.quality");
  const locale = useLocale();
  const [severity, setSeverity] = useState<SeverityFilter>("all");
  const counts = countBySeverity(issues);
  const shown = filterIssues(issues, severity);
  const options: SeverityFilter[] = ["all", ...SEVERITIES];

  return (
    <section className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-semibold">{t("issuesTitle", { count: issues.length })}</h2>
        <div role="group" aria-label={t("severityFilter")} className="flex flex-wrap gap-1">
          {options.map((s) => (
            <button
              key={s}
              type="button"
              aria-pressed={severity === s}
              onClick={() => setSeverity(s)}
              className={`rounded-md border px-2.5 py-1 text-xs ${severity === s ? "bg-primary text-primary-foreground" : ""}`}
            >
              {t(`severity.${s}`)}
              {s !== "all" && ` (${counts[s]})`}
            </button>
          ))}
        </div>
      </div>
      {shown.length === 0 ? (
        <p className="text-sm text-muted">{t("noIssues")}</p>
      ) : (
        <div className="overflow-x-auto rounded-lg border bg-surface">
          <table className="w-full text-sm">
            <thead className="bg-background text-xs uppercase tracking-wide text-muted">
              <tr>
                <th scope="col" className="p-2 text-start">{t("issue")}</th>
                <th scope="col" className="p-2 text-start">{t("severityLabel")}</th>
                <th scope="col" className="p-2 text-start">{t("column")}</th>
                <th scope="col" className="p-2 text-end">{t("affectedRows")}</th>
                <th scope="col" className="p-2 text-start">{t("examples")}</th>
                <th scope="col" className="p-2 text-start">{t("fix")}</th>
              </tr>
            </thead>
            <tbody>
              {shown.map((i) => (
                <tr key={i.id} className="border-t align-top">
                  <td className="p-2">{t(`types.${i.type}`)}</td>
                  <td className="p-2">
                    <span className={`rounded px-2 py-0.5 text-xs ${TONE[i.severity]}`}>{t(`severity.${i.severity}`)}</span>
                  </td>
                  <td className="p-2 font-mono" dir="ltr">{i.column ?? "—"}</td>
                  <td className="p-2 text-end tabular-nums">{formatNumber(i.affectedRows, locale)}</td>
                  <td className="p-2" dir="auto">{i.type === "pii" ? "•••" : i.examples.map((e) => (e === WHOLE_ROW ? t("wholeRow") : e)).join(" · ")}</td>
                  <td className="p-2">{t(`fixes.${i.type}`)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
