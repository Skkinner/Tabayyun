// data.mock — MOCK mode: returns the Demo A fixtures with origin "simulated" (WBS 3.1.1 · Member 3).
// Same JSON as apps/api/app/modules/data/fixtures (single source). A missing fixture returns
// ApiError NOT_FOUND; this service never throws.
import type { ApiResponse } from "@/contracts/common";
import type { CleaningResult, Dataset, DatasetMatch, IntegrationResult, QualityReport } from "@/contracts/data";

import bench from "../mocks/bench.results.json";
import cleaning from "../mocks/cleaning.demo_a.json";
import datasets from "../mocks/datasets.demo_a.json";
import eda from "../mocks/eda.demo_a.json";
import integration from "../mocks/integration.demo_a.json";
import quality from "../mocks/quality.demo_a.json";
import { scaledQuality, scriptWithDecisions } from "../components/cleaning/cleaning-utils";
import type { EdaStats } from "../components/quality/quality-utils";
import type { BenchResults, CleaningDecisionInput, ColumnPair, DataService, MatchDecisionInput } from "./data.service";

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

// Cleaning decisions live in memory for the session, like the API's session (reset on reload).
const CLEANING = cleaning as unknown as CleaningResult;
let cleaningState: Pick<CleaningResult, "operations" | "history"> = { operations: CLEANING.operations, history: [] };

/** Back to the fixture (tests). */
export function resetMockCleaning(): void {
  cleaningState = { operations: CLEANING.operations, history: [] };
}

// Match decisions, same idea (3.5.2).
const INTEGRATION = integration as unknown as IntegrationResult;
let matchState: DatasetMatch[] = INTEGRATION.matches;

/** Pairs the user skipped ("left|right"): kept until undone, like the API session (3.5.2). */
const skippedPairs = new Set<string>();

export function resetMockIntegration(): void {
  matchState = INTEGRATION.matches;
  skippedPairs.clear();
}

function integrationView(): IntegrationResult {
  const matched = matchState.filter((m) => m.status === "auto" || m.status === "accepted").length;
  const unmatched = matchState.filter((m) => m.status === "unmatched" || m.status === "rejected").length;
  return { ...INTEGRATION, matches: matchState, matchedCount: matched, unmatchedCount: unmatched };
}

function cleaningView(datasetId: string): CleaningResult {
  return {
    ...CLEANING,
    datasetId,
    operations: cleaningState.operations,
    history: cleaningState.history,
    script: scriptWithDecisions(CLEANING.script, cleaningState.operations),
    qualityAfter: scaledQuality(CLEANING.qualityBefore, CLEANING.qualityAfter, cleaningState.operations),
  };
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
    return ok(cleaningView(datasetId));
  },

  decide(datasetId, decisions: CleaningDecisionInput[]) {
    if (datasetId !== WITH_REPORTS) return notFound(`cleaning of ${datasetId}`);
    const ids = new Set(cleaningState.operations.map((o) => o.id));
    const bad = decisions.find((d) => !ids.has(d.operationId));
    if (bad) {
      return Promise.resolve({
        ok: false,
        error: { code: "VALIDATION", message: `unknown operation '${bad.operationId}'` },
        requestId: "mock",
      } as ApiResponse<CleaningResult>);
    }
    const at = new Date().toISOString();
    for (const d of decisions) {
      cleaningState.operations = cleaningState.operations.map((op) => (op.id === d.operationId ? { ...op, decision: d.decision } : op));
      cleaningState.history = [...cleaningState.history, { at, operationId: d.operationId, decision: d.decision === "pending" ? "undone" : d.decision }];
    }
    return ok(cleaningView(datasetId));
  },

  integrate(_projectId, leftDatasetId, rightDatasetId, skip = false, columns?: ColumnPair, resume = false) {
    const base = integrationView();
    if (!skip && (leftDatasetId !== base.leftDatasetId || rightDatasetId !== base.rightDatasetId)) {
      return notFound(`integration of ${leftDatasetId} with ${rightDatasetId}`);
    }
    const pair = `${leftDatasetId}|${rightDatasetId}`;
    if (skip) skippedPairs.add(pair);
    else if (resume || columns) skippedPairs.delete(pair);
    if (skippedPairs.has(pair)) {
      return ok({ ...base, leftDatasetId, rightDatasetId, matches: [], matchedCount: 0, unmatchedCount: 0, skipped: true, mergedPreview: [] });
    }
    if (!columns || columns.left === INTEGRATION.joinKeys[0]?.left) {
      // Same file column: the same matches; only the reference column shown changes.
      return ok({ ...base, leftDatasetId, rightDatasetId, joinKeys: columns ? [columns] : base.joinKeys });
    }
    const column = DEMO_DATASETS.find((d) => d.id === leftDatasetId)?.schema.columns.find((c) => c.name === columns.left);
    if (!column || column.pii) {
      return Promise.resolve({
        ok: false,
        error: { code: "VALIDATION", message: `'${columns.left}' cannot be a join key` },
        requestId: "mock",
      } as ApiResponse<IntegrationResult>);
    }
    // Another file column holds no hospital names (Demo A): nothing links, like the API.
    const values = [...new Set(column.sample.map(String).filter(Boolean))];
    const matches: DatasetMatch[] = values.map((v, i) => ({
      id: `m_${String(i + 1).padStart(2, "0")}`,
      leftValue: v,
      confidence: 0,
      method: "fuzzy",
      status: "unmatched",
    }));
    return ok({ ...base, leftDatasetId, rightDatasetId, joinKeys: [columns], matches, matchedCount: 0, unmatchedCount: matches.length, mergedPreview: [] });
  },

  decideMatches(_projectId, leftDatasetId, rightDatasetId, decisions: MatchDecisionInput[]) {
    const byId = new Map(matchState.map((m) => [m.id, m]));
    const bad = decisions.find((d) => !byId.has(d.matchId) || byId.get(d.matchId)?.status === "auto" || byId.get(d.matchId)?.status === "unmatched");
    if (bad) {
      return Promise.resolve({
        ok: false,
        error: { code: "VALIDATION", message: `match '${bad.matchId}' cannot be decided` },
        requestId: "mock",
      } as ApiResponse<IntegrationResult>);
    }
    const chosen = new Map(decisions.map((d) => [d.matchId, d.decision]));
    matchState = matchState.map((m) => (chosen.has(m.id) ? { ...m, status: chosen.get(m.id)! } : m));
    return ok({ ...integrationView(), leftDatasetId, rightDatasetId });
  },

  getBenchResults() {
    return ok(bench as unknown as BenchResults);
  },

  exportUrl(datasetId) {
    return `/api/datasets/${datasetId}/cleaning/export`;
  },
};
