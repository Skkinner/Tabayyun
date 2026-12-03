// data.api — API mode: calls the FastAPI data endpoints (WBS 3.3.1 · Member 3).
// TODO(release 0.1): swap `request` for the typed client in "@/lib/api" (Member 1); method names stay.
import type { ApiResponse } from "@/contracts/common";
import type { CleaningResult, Dataset, IntegrationResult, QualityReport } from "@/contracts/data";

import type { EdaStats } from "../components/quality/quality-utils";
import type { BenchResults, DataService } from "./data.service";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "/api";

async function request<T>(path: string, init?: RequestInit): Promise<ApiResponse<T>> {
  try {
    const res = await fetch(`${BASE}${path}`, init);
    return (await res.json()) as ApiResponse<T>;
  } catch {
    return { ok: false, error: { code: "UNKNOWN", message: "The server could not be reached." }, requestId: "client" } as ApiResponse<T>;
  }
}

const json = (body: unknown): RequestInit => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const dataApi: DataService = {
  listDatasets: (projectId) => request<Dataset[]>(`/projects/${projectId}/datasets`),

  uploadDataset(projectId, file, onProgress) {
    const body = new FormData();
    body.append("file", file);
    if (!onProgress || typeof XMLHttpRequest === "undefined") {
      return request<Dataset>(`/projects/${projectId}/datasets`, { method: "POST", body });
    }
    // XMLHttpRequest, not fetch: only XHR reports upload progress in browsers.
    return new Promise((resolve) => {
      const xhr = new XMLHttpRequest();
      const fail = (message: string) =>
        resolve({ ok: false, error: { code: "UPLOAD_FAILED", message }, requestId: "client" } as ApiResponse<Dataset>);
      xhr.open("POST", `${BASE}/projects/${projectId}/datasets`);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) onProgress((e.loaded / e.total) * 100);
      };
      xhr.onload = () => {
        try {
          onProgress(100);
          resolve(JSON.parse(xhr.responseText) as ApiResponse<Dataset>);
        } catch {
          fail("The server answered with something that is not JSON.");
        }
      };
      xhr.onerror = () => fail("The server could not be reached.");
      xhr.send(body);
    });
  },

  getQuality: (datasetId) => request<QualityReport>(`/datasets/${datasetId}/quality`),
  getEda: (datasetId) => request<EdaStats>(`/datasets/${datasetId}/quality/eda`),
  reportUrl: (datasetId) => `${BASE}/datasets/${datasetId}/quality/report`,
  getCleaning: (datasetId) => request<CleaningResult>(`/datasets/${datasetId}/cleaning`),
  decide: (datasetId, decisions) => request<CleaningResult>(`/datasets/${datasetId}/cleaning/decisions`, json(decisions)),
  integrate: (projectId, leftDatasetId, rightDatasetId, skip = false) =>
    request<IntegrationResult>(`/projects/${projectId}/integration`, json({ leftDatasetId, rightDatasetId, skip })),
  getBenchResults: () => request<BenchResults>(`/bench/results`),
  exportUrl: (datasetId) => `${BASE}/datasets/${datasetId}/cleaning/export`,
};
