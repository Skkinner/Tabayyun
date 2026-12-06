"use client";
// useIntegration — runs the matching for two datasets, sends match decisions, skips (WBS 3.5.2 · Member 3).
import { useCallback, useEffect, useState } from "react";

import type { IntegrationResult } from "@/contracts/data";

import { type MatchDecisionInput, getDataService } from "../services/data.service";

export type IntegrationState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "error"; code: string }
  | { status: "ready"; result: IntegrationResult; saving: boolean; saveError?: string };

export function useIntegration(projectId: string, left: string, right: string) {
  const [state, setState] = useState<IntegrationState>({ status: "idle" });

  const run = useCallback(
    async (skip = false) => {
      if (!left || !right || left === right) {
        setState({ status: "idle" });
        return;
      }
      setState({ status: "loading" });
      const res = await getDataService().integrate(projectId, left, right, skip);
      setState(res.ok ? { status: "ready", result: res.data, saving: false } : { status: "error", code: res.error.code });
    },
    [projectId, left, right],
  );

  useEffect(() => {
    void run(false);
  }, [run]);

  const decide = useCallback(
    async (decisions: MatchDecisionInput[]) => {
      if (decisions.length === 0) return;
      setState((s) => (s.status === "ready" ? { ...s, saving: true, saveError: undefined } : s));
      const res = await getDataService().decideMatches(projectId, left, right, decisions);
      setState((s) => {
        if (s.status !== "ready") return s;
        return res.ok ? { status: "ready", result: res.data, saving: false } : { ...s, saving: false, saveError: res.error.code };
      });
    },
    [projectId, left, right],
  );

  return { state, decide, skip: () => run(true), retry: () => run(false) };
}
