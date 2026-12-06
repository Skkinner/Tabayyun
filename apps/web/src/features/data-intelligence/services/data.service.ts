// data.service — interface + factory choosing data.mock or data.api (WBS 3.1.1 · Member 3).
// Both implementations return ApiResponse<T> envelopes so callers handle one shape.
import type { ApiResponse } from "@/contracts/common";
import type { CleaningResult, Dataset, IntegrationResult, QualityReport } from "@/contracts/data";
import { dataSource } from "@/lib/api";

import type { EdaStats } from "../components/quality/quality-utils";
import { dataApi } from "./data.api";
import { dataMock } from "./data.mock";

export type MatchDecisionInput = { matchId: string; decision: "accepted" | "rejected" };
/** Column mapping (3.5.2): the file column to match and the reference column to show and join. */
export type ColumnPair = { left: string; right: string };

/** "pending" undoes an earlier decision (history records "undone"). */
export type CleaningDecisionInput = { operationId: string; decision: "approved" | "rejected" | "pending" };
type BenchStat = { mean: number; min: number; max: number };
/** GET /bench/results (3.6.1). Module-local: not in Contracts v1. */
export type BenchResults = {
  status: string;
  seed?: number;
  seeds?: number[];
  rows: unknown[];
  unseen?: unknown[];
  matching?: { precision: BenchStat; recall: BenchStat; f1: BenchStat; reviewCorrect: BenchStat };
  falseRepairs?: { ours: BenchStat; noRules: BenchStat; cellsChecked: number };
  baselines?: string[];
  notRun?: { name: string; reason: string }[];
  note?: string;
};

export interface DataService {
  listDatasets(projectId: string): Promise<ApiResponse<Dataset[]>>;
  /** onProgress: 0–100 while the file is sent (API mode reports real progress). */
  uploadDataset(projectId: string, file: File, onProgress?: (percent: number) => void): Promise<ApiResponse<Dataset>>;
  /** projectId: the project whose activity drawer shows the Profiling Agent events. */
  getQuality(datasetId: string, projectId?: string): Promise<ApiResponse<QualityReport>>;
  getEda(datasetId: string): Promise<ApiResponse<EdaStats>>;
  /** Downloadable HTML report (3.2.2). */
  reportUrl(datasetId: string): string;
  /** Cleaning sessions are per project: pass projectId so two projects never share decisions. */
  getCleaning(datasetId: string, projectId?: string): Promise<ApiResponse<CleaningResult>>;
  decide(datasetId: string, decisions: CleaningDecisionInput[], projectId?: string): Promise<ApiResponse<CleaningResult>>;
  /**
   * columns: column mapping; omitted → the pair the matcher suggests. A Skip is kept (a reload still
   * answers skipped) until resume is true or columns are picked.
   */
  integrate(
    projectId: string,
    leftDatasetId: string,
    rightDatasetId: string,
    skip?: boolean,
    columns?: ColumnPair,
    resume?: boolean,
  ): Promise<ApiResponse<IntegrationResult>>;
  /** accepted / rejected for matches that need review (module endpoint, 3.5.2). */
  decideMatches(projectId: string, leftDatasetId: string, rightDatasetId: string, decisions: MatchDecisionInput[]): Promise<ApiResponse<IntegrationResult>>;
  getBenchResults(): Promise<ApiResponse<BenchResults>>;
  exportUrl(datasetId: string, projectId?: string): string;
}

/** Mock or API from Member 1's switch: NEXT_PUBLIC_DATA_SOURCE_DATA, else NEXT_PUBLIC_DATA_SOURCE, else mock. */
export function getDataService(): DataService {
  return dataSource("data") === "api" ? dataApi : dataMock;
}
