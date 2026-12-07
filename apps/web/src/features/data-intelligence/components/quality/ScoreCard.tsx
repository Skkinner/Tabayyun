// ScoreCard — the quality score and how it is computed (WBS 3.3.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import type { QualityReport } from "@/contracts/data";

import { formatNumber, formulaTerms } from "./quality-utils";

export function ScoreCard({ report }: { report: QualityReport }) {
  const t = useTranslations("data.quality");
  const locale = useLocale();
  const terms = formulaTerms(report);
  return (
    <section className="space-y-3 rounded-lg border bg-surface p-5" aria-labelledby="quality-score">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h2 id="quality-score" className="text-sm text-muted">{t("score")}</h2>
          <p className="tabular text-5xl font-bold tracking-tight text-primary" dir="ltr">
            {formatNumber(report.score, locale)}
            <span className="text-lg font-normal text-muted"> / 100</span>
          </p>
        </div>
        {report.origin === "simulated" && (
          <span className="rounded-full border border-dashed border-border px-2 py-0.5 text-xs text-muted">{t("simulated")}</span>
        )}
      </div>
      <p className="text-sm" dir="ltr">
        {terms.map((term, i) => (
          <span key={term.dimension}>
            {i > 0 && " + "}
            <span title={t(`dimensions.${term.dimension}`)}>
              {term.weight.toFixed(2)} × {formatNumber(term.score, "en")}
            </span>
          </span>
        ))}
        {" = "}
        <strong>{formatNumber(report.score, "en")}</strong>
      </p>
      <p className="text-xs text-muted">{t("formulaNote")}</p>
    </section>
  );
}
