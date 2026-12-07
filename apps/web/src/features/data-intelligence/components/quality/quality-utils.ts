// Pure helpers for the quality page (WBS 3.3.2 · Member 3). No React here, so they are unit-tested.
import type { DataQualityIssue, QualityDimension, QualityReport } from "@/contracts/data";

export const DIMENSIONS: QualityDimension[] = ["completeness", "validity", "consistency", "uniqueness", "timeliness"];
export const SEVERITIES: DataQualityIssue["severity"][] = ["critical", "high", "medium", "low"];
export type SeverityFilter = DataQualityIssue["severity"] | "all";

/** EDA numbers from GET /datasets/{id}/quality/eda (not in Contracts v1: module-local type). */
export type EdaStats = {
  missingByColumn: Record<string, number>;
  numbers: Record<string, Record<string, number>>;
  categories: Record<string, Record<string, number>>;
};

export type FormulaTerm = { dimension: QualityDimension; weight: number; score: number; points: number };

/** weight × score per dimension; the points add up to the report score (± rounding). */
export function formulaTerms(report: Pick<QualityReport, "weights" | "dimensionScores">): FormulaTerm[] {
  return DIMENSIONS.map((d) => {
    const weight = report.weights[d] ?? 0;
    const score = report.dimensionScores[d] ?? 0;
    return { dimension: d, weight, score, points: Math.round(weight * score * 10) / 10 };
  });
}

/** Issues of one severity (or all), most severe first, then most rows. */
export function filterIssues(issues: DataQualityIssue[], severity: SeverityFilter): DataQualityIssue[] {
  return issues
    .filter((i) => severity === "all" || i.severity === severity)
    .slice()
    .sort((a, b) => SEVERITIES.indexOf(a.severity) - SEVERITIES.indexOf(b.severity) || b.affectedRows - a.affectedRows);
}

export function countBySeverity(issues: DataQualityIssue[]): Record<DataQualityIssue["severity"], number> {
  const out = { critical: 0, high: 0, medium: 0, low: 0 };
  for (const i of issues) out[i.severity] += 1;
  return out;
}

/** Bar width in percent of the largest value (0–100). */
export function barPercent(value: number, max: number): number {
  if (!(max > 0) || !(value > 0)) return 0;
  return Math.min(100, Math.round((value / max) * 1000) / 10);
}

export type Bar = { label: string; value: number; percent: number };

/** Missing cells per column as bars (share of rows), largest first. */
export function missingBars(eda: EdaStats, rows: number): Bar[] {
  return Object.entries(eda.missingByColumn)
    .map(([label, value]) => ({ label, value, percent: barPercent(value, rows) }))
    .sort((a, b) => b.value - a.value);
}

/** Top values of one category column as bars (relative to the most common value). */
export function distributionBars(eda: EdaStats, column: string, limit = 10): Bar[] {
  const entries = Object.entries(eda.categories[column] ?? {}).slice(0, limit);
  const max = Math.max(0, ...entries.map(([, n]) => n));
  return entries.map(([label, value]) => ({ label, value, percent: barPercent(value, max) }));
}

export const STAT_KEYS = ["count", "mean", "std", "min", "25%", "50%", "75%", "max"] as const;

export function formatNumber(value: number | undefined, locale: string): string {
  if (value === undefined || Number.isNaN(value)) return "—";
  return new Intl.NumberFormat(locale === "ar" ? "ar-SA-u-nu-latn" : "en", { maximumFractionDigits: 1 }).format(value);
}
