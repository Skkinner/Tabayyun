// WBS 3.1.1 · mock service returns typed envelopes; missing fixtures return NOT_FOUND, never throw.
import { describe, expect, it } from "vitest";

import { dataMock } from "../services/data.mock";

describe("dataMock", () => {
  it("lists the 4 Demo A files and the failed upload", async () => {
    const res = await dataMock.listDatasets("p1");
    expect(res.ok).toBe(true);
    if (res.ok) {
      expect(res.data).toHaveLength(5);
      expect(res.data.filter((d) => d.uploadStatus === "failed")).toHaveLength(1);
      expect(res.origin).toBe("simulated");
    }
  });

  it("returns the quality report with the 8 Saudi issue types", async () => {
    const res = await dataMock.getQuality("ds_er_visits");
    expect(res.ok && res.data.issues.length).toBeGreaterThanOrEqual(8);
  });

  it("returns the 10 cleaning operations of the engine, 2 ambiguous", async () => {
    const res = await dataMock.getCleaning("ds_er_visits");
    expect(res.ok && res.data.operations.length).toBe(10);
    expect(res.ok && res.data.operations.filter((o) => o.kind === "ambiguous").length).toBe(2);
  });

  it("applies decisions", async () => {
    const res = await dataMock.decide("ds_er_visits", [{ operationId: "op_01", decision: "approved" }]);
    expect(res.ok && res.data.operations[0].decision).toBe("approved");
  });

  it("returns the matching service's 86 matches, or none when skipped", async () => {
    const full = await dataMock.integrate("p1", "ds_er_visits", "ds_hospitals");
    const skipped = await dataMock.integrate("p1", "ds_er_visits", "ds_hospitals", true);
    expect(full.ok && full.data.matches.length).toBe(86);
    expect(skipped.ok && skipped.data.skipped).toBe(true);
  });

  it("returns NOT_FOUND for a dataset without fixtures", async () => {
    const res = await dataMock.getQuality("ds_unknown");
    expect(res.ok).toBe(false);
    if (!res.ok) expect(res.error.code).toBe("NOT_FOUND");
  });
});
