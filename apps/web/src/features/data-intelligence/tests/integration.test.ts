// WBS 3.5.2 · integration page: uncertain matches must be decided before continuing; skip works.
// The mock is the matching service's own output on Demo A (86 spellings, 16 to review).
import { beforeEach, describe, expect, it } from "vitest";

import type { Dataset, IntegrationResult } from "@/contracts/data";

import {
  canContinue,
  counts,
  groupMatches,
  mappableColumns,
  percent,
  previewColumns,
  suggestKeys,
  unmatchedOf,
} from "../components/integration/integration-utils";
import datasets from "../mocks/datasets.demo_a.json";
import { dataMock, resetMockIntegration } from "../services/data.mock";

const [er, hospitals, hajj] = datasets as unknown as Dataset[];
const P = "demo";

beforeEach(() => resetMockIntegration());

async function run(skip = false): Promise<IntegrationResult> {
  const res = await dataMock.integrate(P, er.id, hospitals.id, skip);
  if (!res.ok) throw new Error(res.error.code);
  return res.data;
}

describe("uncertain matches block Continue until decided", () => {
  it("starts with matches to decide, so Continue is blocked", async () => {
    const r = await run();
    const g = groupMatches(r.matches);
    expect(g.review.length).toBe(16);
    expect(g.review.every((m) => m.method === "code")).toBe(true);
    expect(canContinue(r)).toBe(false);
  });

  it("deciding every uncertain match unblocks Continue", async () => {
    const r = await run();
    const review = groupMatches(r.matches).review;
    const half = review.slice(0, 8).map((m) => ({ matchId: m.id, decision: "accepted" as const }));
    const rest = review.slice(8).map((m) => ({ matchId: m.id, decision: "rejected" as const }));
    const partly = await dataMock.decideMatches(P, er.id, hospitals.id, half);
    expect(partly.ok && canContinue(partly.data)).toBe(false);
    const done = await dataMock.decideMatches(P, er.id, hospitals.id, rest);
    if (!done.ok) throw new Error();
    expect(canContinue(done.data)).toBe(true);
    expect(done.data.matchedCount).toBe(70 + 8);
    expect(done.data.unmatchedCount).toBe(8);
    expect(counts(done.data.matches)).toEqual({ matched: 78, unmatched: 8, review: 0 });
  });

  it("automatic matches cannot be decided", async () => {
    const r = await run();
    const auto = groupMatches(r.matches).auto[0];
    const res = await dataMock.decideMatches(P, er.id, hospitals.id, [{ matchId: auto.id, decision: "rejected" }]);
    expect(res.ok).toBe(false);
  });
});

describe("files that cannot be linked (5.3.1)", () => {
  it("answers NOT_FOUND instead of showing the hospital matches", async () => {
    const res = await dataMock.integrate(P, er.id, hajj.id);
    expect(res.ok).toBe(false);
    if (!res.ok) expect(res.error.code).toBe("NOT_FOUND");
  });

  it("can still be skipped", async () => {
    const res = await dataMock.integrate(P, er.id, hajj.id, true);
    expect(res.ok && res.data.skipped).toBe(true);
  });
});

describe("skip", () => {
  it("returns an empty, skipped result that allows Continue", async () => {
    const r = await run(true);
    expect(r.skipped).toBe(true);
    expect(r.matches).toEqual([]);
    expect(canContinue(r)).toBe(true);
  });

  it("stays skipped after a reload, and undoing it brings the matches and decisions back", async () => {
    const before = await run();
    const review = groupMatches(before.matches).review[0];
    if (!review) throw new Error("expected a match to decide");
    await dataMock.decideMatches(P, er.id, hospitals.id, [{ matchId: review.id, decision: "accepted" }]);
    await run(true);
    expect((await run()).skipped).toBe(true); // a reload keeps the skip
    const back = await dataMock.integrate(P, er.id, hospitals.id, false, undefined, true);
    if (!back.ok) throw new Error(back.error.code);
    expect(back.data.skipped).toBe(false);
    expect(back.data.matches.find((m) => m.id === review.id)?.status).toBe("accepted");
  });

  it("picking columns is also a way back", async () => {
    await run(true);
    const res = await dataMock.integrate(P, er.id, hospitals.id, false, { left: "hospital", right: "name_ar" });
    expect(res.ok && res.data.skipped).toBe(false);
  });
});

describe("keys and preview", () => {
  it("puts the matcher's key first, then similar column names, never personal data", () => {
    const keys = suggestKeys(er, hospitals, [{ left: "hospital", right: "name_en" }]);
    expect(keys[0]).toEqual({ left: "hospital", right: "name_en", reason: "api" });
    expect(keys).toContainEqual({ left: "region", right: "region_code", reason: "name" });
    expect(keys.some((k) => k.left.startsWith("supervisor"))).toBe(false);
    expect(suggestKeys(er, undefined)).toEqual([]);
  });

  it("finds no key between unrelated files", () => {
    expect(suggestKeys(hospitals, hajj).every((k) => k.reason !== "api")).toBe(true);
  });

  it("merged preview shows reference columns last and masks personal data", async () => {
    const r = await run();
    const cols = previewColumns(r.mergedPreview);
    expect(cols.indexOf("ref_beds")).toBeGreaterThan(cols.indexOf("er_visits"));
    expect(r.mergedPreview.every((row) => row.supervisor_name === "[MASKED]")).toBe(true);
  });

  it("formats confidence as a percent", () => {
    expect(percent(0.85)).toBe("85%");
  });
});

describe("column mapping (3.5.2)", () => {
  it("never offers personal-data columns as keys", () => {
    const names = mappableColumns(er).map((c) => c.name);
    expect(names).toContain("hospital");
    expect(names.some((n) => n.startsWith("supervisor"))).toBe(false);
    expect(mappableColumns(undefined)).toEqual([]);
  });

  it("the same file column keeps the matches and shows the chosen reference column", async () => {
    const res = await dataMock.integrate(P, er.id, hospitals.id, false, { left: "hospital", right: "name_ar" });
    if (!res.ok) throw new Error(res.error.code);
    expect(res.data.joinKeys).toEqual([{ left: "hospital", right: "name_ar" }]);
    expect(counts(res.data.matches).review).toBe(16);
  });

  it("another file column links nothing, and every value is listed as not linked", async () => {
    const res = await dataMock.integrate(P, er.id, hospitals.id, false, { left: "region", right: "name_en" });
    if (!res.ok) throw new Error(res.error.code);
    expect(res.data.joinKeys[0]?.left).toBe("region");
    expect(res.data.matchedCount).toBe(0);
    expect(unmatchedOf(res.data.matches).length).toBe(res.data.matches.length);
    expect(canContinue(res.data)).toBe(true);
  });

  it("refuses a personal-data or unknown column", async () => {
    for (const left of ["supervisor_mobile", "nope"]) {
      const res = await dataMock.integrate(P, er.id, hospitals.id, false, { left, right: "name_en" });
      expect(res.ok).toBe(false);
      if (!res.ok) expect(res.error.code).toBe("VALIDATION");
    }
  });

  it("lists unmatched values closest first, without the rejected ones", async () => {
    const r = await run();
    const list = unmatchedOf(r.matches);
    expect(list.every((m) => m.status === "unmatched")).toBe(true);
    expect(list.map((m) => m.confidence)).toEqual([...list.map((m) => m.confidence)].sort((a, b) => b - a));
  });
});
