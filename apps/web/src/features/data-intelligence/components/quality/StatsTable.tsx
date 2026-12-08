// StatsTable — describe() of the number columns (WBS 3.3.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import { type EdaStats, STAT_KEYS, formatNumber } from "./quality-utils";

export function StatsTable({ eda }: { eda: EdaStats }) {
  const t = useTranslations("data.quality");
  const locale = useLocale();
  const columns = Object.entries(eda.numbers);
  if (columns.length === 0) return null;
  return (
    <section className="space-y-2">
      <h2 className="font-semibold">{t("statsTitle")}</h2>
      <div className="overflow-x-auto rounded-lg border bg-surface">
        <table className="w-full text-sm">
          <thead className="bg-background text-xs uppercase tracking-wide text-muted">
            <tr>
              <th scope="col" className="p-2 text-start">{t("column")}</th>
              {STAT_KEYS.map((k) => (
                <th key={k} scope="col" className="p-2 text-end">{t(`stats.${k.replace("%", "p")}`)}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {columns.map(([name, s]) => (
              <tr key={name} className="border-t">
                <th scope="row" className="p-2 text-start font-mono font-normal" dir="ltr">{name}</th>
                {STAT_KEYS.map((k) => (
                  <td key={k} className="p-2 text-end tabular-nums">{formatNumber(s[k], locale)}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted">{t("statsNote")}</p>
    </section>
  );
}
