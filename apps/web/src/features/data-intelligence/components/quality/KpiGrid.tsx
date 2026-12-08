// KpiGrid — rows, columns, missing, duplicate and invalid counts (WBS 3.3.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import type { QualityReport } from "@/contracts/data";

import { formatNumber } from "./quality-utils";

const KPIS = ["rows", "columns", "missingCells", "duplicateRows", "invalidValues"] as const;

export function KpiGrid({ report }: { report: QualityReport }) {
  const t = useTranslations("data.quality.kpis");
  const locale = useLocale();
  return (
    <dl className="grid grid-cols-2 gap-3 sm:grid-cols-5">
      {KPIS.map((k) => (
        <div key={k} className="rounded-lg border bg-surface p-3">
          <dt className="text-xs text-muted">{t(k)}</dt>
          <dd className="text-xl font-semibold">{formatNumber(report[k], locale)}</dd>
        </div>
      ))}
    </dl>
  );
}
