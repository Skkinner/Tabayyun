// QualityCompare — quality score before and after the approved operations (WBS 3.4.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import type { CleaningResult } from "@/contracts/data";

import { formatNumber } from "../quality/quality-utils";

export function QualityCompare({ result }: { result: CleaningResult }) {
  const t = useTranslations("data.cleaning");
  const locale = useLocale();
  const delta = Math.round((result.qualityAfter - result.qualityBefore) * 10) / 10;
  return (
    <div className="flex flex-wrap items-end gap-6 rounded-lg border bg-surface p-4" aria-label={t("quality")}>
      <div>
        <p className="text-xs text-muted">{t("before")}</p>
        <p className="text-3xl font-bold" dir="ltr">{formatNumber(result.qualityBefore, locale)}</p>
      </div>
      <span aria-hidden="true" className="pb-2 text-2xl text-muted rtl:rotate-180">→</span>
      <div>
        <p className="text-xs text-muted">{t("after")}</p>
        <p className="text-3xl font-bold text-primary" dir="ltr">{formatNumber(result.qualityAfter, locale)}</p>
      </div>
      <p className="pb-1 text-sm" dir="ltr">{delta >= 0 ? "+" : ""}{formatNumber(delta, locale)}</p>
      {result.origin === "simulated" && <span className="rounded-full border border-dashed border-border px-2 py-0.5 text-xs text-muted">{t("simulated")}</span>}
    </div>
  );
}
