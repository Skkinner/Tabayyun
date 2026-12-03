// data.service — interface + factory choosing data.mock or data.api (WBS 3.1.1 · Member 3).
// Both implementations return ApiResponse<T> envelopes so callers handle one shape.
import type { ApiResponse } from "@/contracts/common";
import type { CleaningResult, Dataset, IntegrationResult, QualityReport } from "@/contracts/data";

import type { EdaStats } from "../components/quality/quality-utils";
import { dataApi } from "./data.api";
import { dataMock } from "./data.mock";

export type CleaningDecisionInput = { operationId: string; decision: "approved" | "rejected" };
export type BenchResults = { status: string; seed?: number; rows: unknown[]; baselines?: string[]; note?: string };

export interface DataService {
  listDatasets(projectId: string): Promise<ApiResponse<Dataset[]>>;
  /** onProgress: 0–100 while the file is sent (API mode reports real progress). */
  uploadDataset(projectId: string, file: File, onProgress?: (percent: number) => void): Promise<ApiResponse<Dataset>>;
  getQuality(datasetId: string): Promise<ApiResponse<QualityReport>>;
  getEda(datasetId: string): Promise<ApiResponse<EdaStats>>;
  /** Downloadable HTML report (3.2.2). */
  reportUrl(datasetId: string): string;
  getCleaning(datasetId: string): Promise<ApiResponse<CleaningResult>>;
  decide(datasetId: string, decisions: CleaningDecisionInput[]): Promise<ApiResponse<CleaningResult>>;
  integrate(projectId: string, leftDatasetId: string, rightDatasetId: string, skip?: boolean): Promise<ApiResponse<IntegrationResult>>;
  getBenchResults(): Promise<ApiResponse<BenchResults>>;
  exportUrl(datasetId: string): string;
}

// TODO(release 0.1): replace with `import { dataSource } from "@/lib/api"` → dataSource("data").
function dataSource(): "mock" | "api" {
  const v = process.env.NEXT_PUBLIC_DATA_SOURCE_DATA ?? process.env.NEXT_PUBLIC_DATA_SOURCE ?? "mock";
  return v === "api" ? "api" : "mock";
}

export function getDataService(): DataService {
  return dataSource() === "api" ? dataApi : dataMock;
}
