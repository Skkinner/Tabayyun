// DimensionBars — the five quality dimensions with their weights (WBS 3.3.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import type { QualityReport } from "@/contracts/data";

import { formatNumber, formulaTerms } from "./quality-utils";

export function DimensionBars({ report }: { report: QualityReport }) {
  const t = useTranslations("data.quality");
  const locale = useLocale();
  return (
    <section className="space-y-2 rounded-lg border bg-surface p-5">
      <h2 className="font-semibold">{t("dimensionsTitle")}</h2>
      <ul className="space-y-2">
        {formulaTerms(report).map((term) => (
          <li key={term.dimension} className="grid grid-cols-[8rem_1fr_3.5rem_3.5rem] items-center gap-2 text-sm">
            <span>{t(`dimensions.${term.dimension}`)}</span>
            <span
              role="meter"
              aria-label={t(`dimensions.${term.dimension}`)}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-valuenow={term.score}
              className="h-1.5 rounded-full bg-border/60"
            >
              <span className="block h-full rounded-full bg-primary" style={{ width: `${Math.min(100, term.score)}%` }} />
            </span>
            <span className="tabular-nums">{formatNumber(term.score, locale)}</span>
            <span className="tabular-nums text-muted">{Math.round(term.weight * 100)}%</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
