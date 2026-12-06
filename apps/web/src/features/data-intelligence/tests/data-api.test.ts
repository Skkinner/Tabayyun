// API mode goes through Member 1's shared client (WBS 1.3.3): paths, JSON bodies, upload progress, switch.
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { dataApi } from "../services/data.api";
import { dataMock } from "../services/data.mock";
import { getDataService } from "../services/data.service";

const mocks = vi.hoisted(() => {
  const okEnvelope = { ok: true, data: null, origin: "computed", requestId: "r" };
  return {
    source: { value: "mock" as "mock" | "api" },
    apiFetch: vi.fn(async (path: string, init?: unknown) => ({ ...okEnvelope, data: { path, init } })),
    apiUpload: vi.fn(async (path: string, form: FormData, opts?: { onProgress?: (f: number) => void }) => {
      opts?.onProgress?.(0.5);
      opts?.onProgress?.(1);
      return { ...okEnvelope, data: { path, hasFile: form.has("file") } };
    }),
  };
});

vi.mock("@/lib/api", () => ({
  apiFetch: mocks.apiFetch,
  apiUpload: mocks.apiUpload,
  apiUrl: (path: string) => `https://api.example${path}`,
  dataSource: () => mocks.source.value,
}));

const { apiFetch, apiUpload } = mocks;

beforeEach(() => {
  apiFetch.mockClear();
  apiUpload.mockClear();
});
afterEach(() => {
  mocks.source.value = "mock";
});

describe("dataApi", () => {
  it("calls the /api endpoints through apiFetch", async () => {
    await dataApi.getQuality("ds_er_visits");
    await dataApi.getEda("ds_er_visits");
    expect(apiFetch.mock.calls.map((c) => c[0])).toEqual([
      "/api/datasets/ds_er_visits/quality",
      "/api/datasets/ds_er_visits/quality/eda",
    ]);
  });

  it("sends decisions as JSON with POST", async () => {
    await dataApi.decide("ds_er_visits", [{ operationId: "op_01", decision: "approved" }]);
    expect(apiFetch).toHaveBeenCalledWith("/api/datasets/ds_er_visits/cleaning/decisions", {
      method: "POST",
      json: [{ operationId: "op_01", decision: "approved" }],
    });
  });

  it("sends match decisions with both dataset ids", async () => {
    await dataApi.decideMatches("p1", "ds_er_visits", "ds_hospitals", [{ matchId: "m_71", decision: "accepted" }]);
    expect(apiFetch).toHaveBeenCalledWith("/api/projects/p1/integration/decisions", {
      method: "POST",
      json: { leftDatasetId: "ds_er_visits", rightDatasetId: "ds_hospitals", decisions: [{ matchId: "m_71", decision: "accepted" }] },
    });
  });

  it("uploads with apiUpload and reports progress as 0–100", async () => {
    const seen: number[] = [];
    await dataApi.uploadDataset("p1", new File(["a,b"], "x.csv"), (p) => seen.push(p));
    expect(apiUpload.mock.calls[0][0]).toBe("/api/projects/p1/datasets");
    expect(seen).toEqual([50, 100]);
  });

  it("builds download links with the shared base URL", () => {
    expect(dataApi.reportUrl("d1")).toBe("https://api.example/api/datasets/d1/quality/report");
    expect(dataApi.exportUrl("d1")).toBe("https://api.example/api/datasets/d1/cleaning/export");
  });
});

describe("getDataService", () => {
  it("follows dataSource('data')", () => {
    expect(getDataService()).toBe(dataMock);
    mocks.source.value = "api";
    expect(getDataService()).toBe(dataApi);
  });
});
