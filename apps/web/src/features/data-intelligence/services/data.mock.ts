// data.mock — MOCK mode: returns the Demo A fixtures with origin "simulated" (WBS 3.1.1 · Member 3).
// Same JSON as apps/api/app/modules/data/fixtures (single source). A missing fixture returns
// ApiError NOT_FOUND; this service never throws.
import type { ApiResponse } from "@/contracts/common";
import type { CleaningResult, Dataset, IntegrationResult, QualityReport } from "@/contracts/data";

import bench from "../mocks/bench.results.json";
import cleaning from "../mocks/cleaning.demo_a.json";
import datasets from "../mocks/datasets.demo_a.json";
import eda from "../mocks/eda.demo_a.json";
import integration from "../mocks/integration.demo_a.json";
import quality from "../mocks/quality.demo_a.json";
import type { EdaStats } from "../components/quality/quality-utils";
import type { BenchResults, CleaningDecisionInput, DataService } from "./data.service";

const DEMO_DATASETS = datasets as unknown as Dataset[];
const WITH_REPORTS = "ds_er_visits"; // the only Demo A file with quality and cleaning fixtures

function ok<T>(data: T): Promise<ApiResponse<T>> {
  return Promise.resolve({ ok: true, data, origin: "simulated", requestId: "mock" } as ApiResponse<T>);
}

function notFound<T>(what: string): Promise<ApiResponse<T>> {
  return Promise.resolve({
    ok: false,
    error: { code: "NOT_FOUND", message: `No mock fixture for ${what}.` },
    requestId: "mock",
  } as ApiResponse<T>);
}

export const dataMock: DataService = {
  listDatasets(projectId) {
    return ok(DEMO_DATASETS.map((d) => ({ ...d, projectId })));
  },

  uploadDataset(projectId, file, onProgress) {
    onProgress?.(100);
    const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
    const base = DEMO_DATASETS[0];
    return ok({
      ...base,
      id: `ds_mock_${Date.now()}`,
      projectId,
      name: file.name,
      fileName: file.name,
      kind: (ext === "xlsx" || ext === "pdf" ? ext : "csv") as Dataset["kind"],
      sizeBytes: file.size,
      ocrStatus: ext === "pdf" ? "pending" : "not_required",
    });
  },

  getQuality(datasetId) {
    if (datasetId !== WITH_REPORTS) return notFound(`quality of ${datasetId}`);
    return ok({ ...(quality as unknown as QualityReport), datasetId });
  },

  getEda(datasetId) {
    if (datasetId !== WITH_REPORTS) return notFound(`EDA of ${datasetId}`);
    return ok(eda as unknown as EdaStats);
  },

  reportUrl(datasetId) {
    return `/api/datasets/${datasetId}/quality/report`;
  },

  getCleaning(datasetId) {
    if (datasetId !== WITH_REPORTS) return notFound(`cleaning of ${datasetId}`);
    return ok({ ...(cleaning as unknown as CleaningResult), datasetId });
  },

  decide(datasetId, decisions: CleaningDecisionInput[]) {
    if (datasetId !== WITH_REPORTS) return notFound(`cleaning of ${datasetId}`);
    const base = cleaning as unknown as CleaningResult;
    const operations = base.operations.map((op) => {
      const d = decisions.find((x) => x.operationId === op.id);
      return d ? { ...op, decision: d.decision } : op;
    });
    return ok({ ...base, datasetId, operations });
  },

  integrate(_projectId, leftDatasetId, rightDatasetId, skip = false) {
    const base = integration as unknown as IntegrationResult;
    return ok(
      skip
        ? { ...base, leftDatasetId, rightDatasetId, matches: [], matchedCount: 0, unmatchedCount: 0, skipped: true, mergedPreview: [] }
        : { ...base, leftDatasetId, rightDatasetId },
    );
  },

  getBenchResults() {
    return ok(bench as unknown as BenchResults);
  },

  exportUrl(datasetId) {
    return `/api/datasets/${datasetId}/cleaning/export`;
  },
};
