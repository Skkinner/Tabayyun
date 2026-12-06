// WBS 3.3.2 · quality page helpers: score formula, severity filter, bars. Numbers from the Demo A fixture.
import { describe, expect, it } from "vitest";

import type { DataQualityIssue, QualityReport } from "@/contracts/data";

import { type UnseenRow, pct, weakest } from "../components/quality/BenchTable";
import {
  type EdaStats,
  barPercent,
  countBySeverity,
  distributionBars,
  filterIssues,
  formatNumber,
  formulaTerms,
  missingBars,
} from "../components/quality/quality-utils";
import eda from "../mocks/eda.demo_a.json";
import quality from "../mocks/quality.demo_a.json";
import { dataMock } from "../services/data.mock";

const report = quality as unknown as QualityReport;
const stats = eda as unknown as EdaStats;

describe("formulaTerms", () => {
  it("has the five dimensions and adds up to the score", () => {
    const terms = formulaTerms(report);
    expect(terms.map((t) => t.dimension)).toEqual(["completeness", "validity", "consistency", "uniqueness", "timeliness"]);
    const total = terms.reduce((s, t) => s + t.weight * t.score, 0);
    expect(total).toBeCloseTo(report.score, 0);
  });

  it("weights sum to 1", () => {
    expect(formulaTerms(report).reduce((s, t) => s + t.weight, 0)).toBeCloseTo(1, 5);
  });
});

describe("filterIssues", () => {
  const issue = (id: string, severity: DataQualityIssue["severity"], affectedRows: number) =>
    ({ id, severity, affectedRows }) as DataQualityIssue;
  const issues = [issue("a", "low", 5), issue("b", "critical", 1), issue("c", "high", 9), issue("d", "critical", 3)];

  it("keeps all, most severe first, then most rows", () => {
    expect(filterIssues(issues, "all").map((i) => i.id)).toEqual(["d", "b", "c", "a"]);
  });

  it("filters one severity and does not change the input", () => {
    expect(filterIssues(issues, "critical").map((i) => i.id)).toEqual(["d", "b"]);
    expect(issues.map((i) => i.id)).toEqual(["a", "b", "c", "d"]);
  });

  it("counts per severity on the Demo A report", () => {
    const counts = countBySeverity(report.issues);
    expect(Object.values(counts).reduce((s, n) => s + n, 0)).toBe(report.issues.length);
    expect(counts.critical).toBeGreaterThan(0);
  });
});

describe("bars", () => {
  it("barPercent is safe for zero and caps at 100", () => {
    expect(barPercent(5, 0)).toBe(0);
    expect(barPercent(0, 10)).toBe(0);
    expect(barPercent(5, 10)).toBe(50);
    expect(barPercent(20, 10)).toBe(100);
  });

  it("missing bars are sorted, largest first, as a share of rows", () => {
    const bars = missingBars(stats, report.rows);
    expect(bars[0].value).toBeGreaterThanOrEqual(bars[bars.length - 1].value);
    expect(bars[0].percent).toBe(barPercent(bars[0].value, report.rows));
  });

  it("distribution bars are relative to the most common value", () => {
    const bars = distributionBars(stats, "region");
    expect(bars[0].percent).toBe(100);
    expect(bars.length).toBeLessThanOrEqual(10);
    expect(distributionBars(stats, "no_such_column")).toEqual([]);
  });

  it("personal-data columns are never in the distributions", () => {
    expect(Object.keys(stats.categories)).not.toContain("supervisor_name");
    expect(Object.keys(stats.categories)).not.toContain("supervisor_mobile");
  });
});

describe("formatNumber", () => {
  it("uses Western digits in both languages and a dash for missing", () => {
    expect(formatNumber(1044.24, "en")).toBe("1,044.2");
    expect(formatNumber(1044.24, "ar")).toMatch(/1.?044/);
    expect(formatNumber(undefined, "en")).toBe("—");
  });
});

describe("dataMock EDA and report", () => {
  it("returns the Demo A EDA, NOT_FOUND for others", async () => {
    const ok = await dataMock.getEda("ds_er_visits");
    const missing = await dataMock.getEda("ds_other");
    expect(ok.ok && Object.keys(ok.data.missingByColumn)).toContain("visit_date");
    expect(missing.ok).toBe(false);
  });

  it("points the report download at the API", () => {
    expect(dataMock.reportUrl("ds_er_visits")).toBe("/api/datasets/ds_er_visits/quality/report");
  });
});

describe("benchmark table (3.6.1)", () => {
  it("the mock is the real benchmark output", async () => {
    const res = await dataMock.getBenchResults();
    if (!res.ok) throw new Error();
    expect(res.data.status).toBe("ok");
    expect(res.data.rows).toHaveLength(10);
    expect((res.data.unseen ?? []).length).toBe(5);
  });

  it("puts the weakest held-out types first and formats percents", async () => {
    const res = await dataMock.getBenchResults();
    if (!res.ok) throw new Error();
    const rows = weakest(res.data.unseen as UnseenRow[]);
    expect(rows[0].repair.mean).toBeLessThanOrEqual(rows[rows.length - 1].repair.mean);
    expect(pct({ mean: 0.9123, min: 0.9, max: 0.93 })).toBe("91.2%");
    expect(pct(undefined)).toBe("—");
  });
});
