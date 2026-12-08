// data.api — API mode: calls the FastAPI data endpoints (WBS 3.3.1 · Member 3).
// Uses Member 1's shared client (WBS 1.3.3): apiFetch / apiUpload build URLs from
// NEXT_PUBLIC_API_BASE_URL, parse the envelope and map errors; nothing here reads env directly.
import type { CleaningResult, Dataset, IntegrationResult, QualityReport } from "@/contracts/data";
import { apiFetch, apiUpload, apiUrl } from "@/lib/api";

import type { EdaStats } from "../components/quality/quality-utils";
import type { BenchResults, DataService } from "./data.service";

/** Every data endpoint lives under /api (FastAPI router prefix). */
const API = "/api";

/** Adds ?projectId= (cleaning sessions are per project); unchanged when no project is given. */
function withProject(path: string, projectId?: string): string {
  return projectId ? `${path}?projectId=${encodeURIComponent(projectId)}` : path;
}

export const dataApi: DataService = {
  listDatasets: (projectId) => apiFetch<Dataset[]>(`${API}/projects/${projectId}/datasets`),

  uploadDataset(projectId, file, onProgress) {
    const body = new FormData();
    body.append("file", file);
    // apiUpload reports 0..1; the page shows 0–100.
    return apiUpload<Dataset>(`${API}/projects/${projectId}/datasets`, body, {
      onProgress: onProgress ? (fraction) => onProgress(fraction * 100) : undefined,
    });
  },

  getQuality: (datasetId, projectId) =>
    apiFetch<QualityReport>(withProject(`${API}/datasets/${datasetId}/quality`, projectId)),
  getEda: (datasetId) => apiFetch<EdaStats>(`${API}/datasets/${datasetId}/quality/eda`),
  reportUrl: (datasetId) => apiUrl(`${API}/datasets/${datasetId}/quality/report`),
  getCleaning: (datasetId, projectId) =>
    apiFetch<CleaningResult>(withProject(`${API}/datasets/${datasetId}/cleaning`, projectId)),
  decide: (datasetId, decisions, projectId) =>
    apiFetch<CleaningResult>(withProject(`${API}/datasets/${datasetId}/cleaning/decisions`, projectId), {
      method: "POST",
      json: decisions,
    }),
  integrate: (projectId, leftDatasetId, rightDatasetId, skip = false, columns, resume = false) =>
    apiFetch<IntegrationResult>(`${API}/projects/${projectId}/integration`, {
      method: "POST",
      json: {
        leftDatasetId,
        rightDatasetId,
        skip,
        ...(columns ? { leftColumn: columns.left, rightColumn: columns.right } : {}),
        ...(resume ? { resume: true } : {}),
      },
    }),
  decideMatches: (projectId, leftDatasetId, rightDatasetId, decisions) =>
    apiFetch<IntegrationResult>(`${API}/projects/${projectId}/integration/decisions`, {
      method: "POST",
      json: { leftDatasetId, rightDatasetId, decisions },
    }),
  getBenchResults: () => apiFetch<BenchResults>(`${API}/bench/results`),
  exportUrl: (datasetId, projectId) => apiUrl(withProject(`${API}/datasets/${datasetId}/cleaning/export`, projectId)),
};
