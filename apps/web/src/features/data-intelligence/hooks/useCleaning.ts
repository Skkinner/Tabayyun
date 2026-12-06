"use client";
// useCleaning — loads the cleaning result of a dataset and sends decisions (WBS 3.4.2 · Member 3).
import { useCallback, useEffect, useState } from "react";

import type { CleaningResult } from "@/contracts/data";

import { type CleaningDecisionInput, getDataService } from "../services/data.service";

export type CleaningState =
  | { status: "loading" }
  | { status: "error"; code: string }
  | { status: "ready"; result: CleaningResult; saving: boolean; saveError?: string };

export function useCleaning(datasetId: string, projectId?: string) {
  const [state, setState] = useState<CleaningState>({ status: "loading" });
  const [attempt, setAttempt] = useState(0);
  const reload = useCallback(() => setAttempt((n) => n + 1), []);

  useEffect(() => {
    let alive = true;
    setState({ status: "loading" });
    getDataService()
      .getCleaning(datasetId, projectId)
      .then((res) => {
        if (!alive) return;
        setState(res.ok ? { status: "ready", result: res.data, saving: false } : { status: "error", code: res.error.code });
      });
    return () => {
      alive = false;
    };
  }, [datasetId, projectId, attempt]);

  const decide = useCallback(
    async (decisions: CleaningDecisionInput[]) => {
      if (decisions.length === 0) return;
      setState((s) => (s.status === "ready" ? { ...s, saving: true, saveError: undefined } : s));
      const res = await getDataService().decide(datasetId, decisions, projectId);
      setState((s) => {
        if (s.status !== "ready") return s;
        return res.ok ? { status: "ready", result: res.data, saving: false } : { ...s, saving: false, saveError: res.error.code };
      });
    },
    [datasetId, projectId],
  );

  return { state, decide, reload };
}
