// BenchTable — benchmark results (WBS 3.6.1 · Member 3): our pipeline vs the same steps without the
// Saudi rules library, plus the held-out variants the rules were never written for.
import { useTranslations } from "next-intl";

import type { BenchResults } from "../../services/data.service";

type Stat = { mean: number; min: number; max: number };
export type BenchRow = {
  errorType: string;
  injected: number;
  precision: Stat;
  recall: Stat;
  repair: Stat;
  noRulesRecall: Stat;
  noRulesRepair: Stat;
};
export type UnseenRow = { errorType: string; injected: number; recall: Stat; repair: Stat };

export function pct(s: Stat | undefined): string {
  return s ? `${(s.mean * 100).toFixed(1)}%` : "—";
}

/** Weakest held-out types first: where the library still fails. */
export function weakest(rows: UnseenRow[]): UnseenRow[] {
  return [...rows].sort((a, b) => a.repair.mean - b.repair.mean || a.recall.mean - b.recall.mean);
}

export function BenchTable({ results }: { results: BenchResults }) {
  const t = useTranslations("data.bench");
  const tq = useTranslations("data.quality");
  if (results.status !== "ok") return <p className="text-sm text-muted">{t("notRun")}</p>;
  const rows = results.rows as BenchRow[];
  const unseen = weakest((results.unseen ?? []) as UnseenRow[]);
  const m = results.matching;
  const head = (keys: string[]) => (
    <thead className="bg-background text-xs uppercase tracking-wide text-muted">
      <tr>
        {keys.map((k, i) => (
          <th key={k} scope="col" className={`p-2 ${i < 1 ? "text-start" : "text-end"}`}>{t(`cols.${k}`)}</th>
        ))}
      </tr>
    </thead>
  );
  return (
    <section className="space-y-4">
      <div>
        <h2 className="font-semibold">{t("title")}</h2>
        <p className="text-xs text-muted">
          {t("subtitle", { seeds: (results.seeds ?? [results.seed]).join(", ") })}
        </p>
      </div>
      <div className="overflow-x-auto rounded-lg border bg-surface">
        <table className="w-full text-sm">
          {head(["type", "injected", "precision", "recall", "repair", "noRulesRecall", "noRulesRepair"])}
          <tbody>
            {rows.map((r) => (
              <tr key={r.errorType} className="border-t">
                <td className="p-2">{tq(`types.${r.errorType}`)}</td>
                <td className="p-2 text-end tabular-nums">{r.injected}</td>
                <td className="p-2 text-end tabular-nums">{pct(r.precision)}</td>
                <td className="p-2 text-end tabular-nums">{pct(r.recall)}</td>
                <td className="p-2 text-end tabular-nums font-medium">{pct(r.repair)}</td>
                <td className="p-2 text-end tabular-nums text-muted">{pct(r.noRulesRecall)}</td>
                <td className="p-2 text-end tabular-nums text-muted">{pct(r.noRulesRepair)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {m && (
        <p className="text-sm">
          {t("matching", { precision: pct(m.precision), recall: pct(m.recall), f1: pct(m.f1), review: pct(m.reviewCorrect) })}
        </p>
      )}
      {results.falseRepairs && (
        <p className="text-sm">
          {t("falseRepairs", { ours: Math.round(results.falseRepairs.ours.mean), noRules: Math.round(results.falseRepairs.noRules.mean), cells: results.falseRepairs.cellsChecked })}
        </p>
      )}

      {unseen.length > 0 && (
        <div className="space-y-2 rounded-lg border bg-surface border-warning/50 p-4">
          <h3 className="text-sm font-semibold">{t("unseenTitle")}</h3>
          <p className="text-xs text-muted">{t("unseenNote")}</p>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              {head(["type", "injected", "recall", "repair"])}
              <tbody>
                {unseen.map((r) => (
                  <tr key={r.errorType} className={`border-t ${r.repair.mean < 0.5 ? "bg-error/5 text-error" : ""}`}>
                    <td className="p-2">{tq(`types.${r.errorType}`)}</td>
                    <td className="p-2 text-end tabular-nums">{r.injected}</td>
                    <td className="p-2 text-end tabular-nums">{pct(r.recall)}</td>
                    <td className="p-2 text-end tabular-nums font-medium">{pct(r.repair)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      {(results.notRun ?? []).length > 0 && (
        <ul className="list-inside list-disc text-xs text-muted">
          {(results.notRun ?? []).map((n) => (
            <li key={n.name}>{t("notRunItem", { name: n.name, reason: n.reason })}</li>
          ))}
        </ul>
      )}
    </section>
  );
}
