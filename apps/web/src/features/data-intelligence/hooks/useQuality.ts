"use client";
// useQuality — loads the quality report and EDA stats of one dataset (WBS 3.3.2 · Member 3).
import { useCallback, useEffect, useState } from "react";

import type { QualityReport } from "@/contracts/data";

import type { EdaStats } from "../components/quality/quality-utils";
import { type BenchResults, getDataService } from "../services/data.service";

export type QualityState =
  | { status: "loading" }
  | { status: "error"; code: string }
  | { status: "ready"; report: QualityReport; eda: EdaStats | null; bench: BenchResults | null };

export function useQuality(datasetId: string, projectId?: string): QualityState & { reload: () => void } {
  const [state, setState] = useState<QualityState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);
  const reload = useCallback(() => setAttempt((n) => n + 1), []);
  useEffect(() => {
    let alive = true;
    setState({ status: "loading" });
    const service = getDataService();
    Promise.all([service.getQuality(datasetId, projectId), service.getEda(datasetId), service.getBenchResults()]).then(([q, e, b]) => {
      if (!alive) return;
      if (!q.ok) setState({ status: "error", code: q.error.code });
      else setState({ status: "ready", report: q.data, eda: e.ok ? e.data : null, bench: b.ok ? b.data : null });
    });
    return () => {
      alive = false;
    };
  }, [datasetId, projectId, attempt]);
  return { ...state, reload };
}
