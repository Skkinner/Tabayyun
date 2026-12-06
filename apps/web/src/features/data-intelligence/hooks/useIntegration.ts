"use client";
// useIntegration — runs the matching for two datasets, sends match decisions, skips, and re-runs it
// with another column pair (column mapping) (WBS 3.5.2 · Member 3).
import { useCallback, useEffect, useRef, useState } from "react";

import type { IntegrationResult } from "@/contracts/data";

import { type ColumnPair, type MatchDecisionInput, getDataService } from "../services/data.service";

export type IntegrationState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "error"; code: string }
  | { status: "ready"; result: IntegrationResult; saving: boolean; saveError?: string };

export function useIntegration(projectId: string, left: string, right: string) {
  const [state, setState] = useState<IntegrationState>({ status: "idle" });
  // Only the latest request may update the state: a slower answer for an earlier pair is dropped.
  const latest = useRef(0);

  const run = useCallback(
    async (skip = false, columns?: ColumnPair, resume = false) => {
      const request = ++latest.current;
      if (!left || !right || left === right) {
        setState({ status: "idle" });
        return;
      }
      setState({ status: "loading" });
      const res = await getDataService().integrate(projectId, left, right, skip, columns, resume);
      if (request !== latest.current) return;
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
      const request = ++latest.current;
      setState((s) => (s.status === "ready" ? { ...s, saving: true, saveError: undefined } : s));
      const res = await getDataService().decideMatches(projectId, left, right, decisions);
      if (request !== latest.current) return;
      setState((s) => {
        if (s.status !== "ready") return s;
        return res.ok ? { status: "ready", result: res.data, saving: false } : { ...s, saving: false, saveError: res.error.code };
      });
    },
    [projectId, left, right],
  );

  /** Column mapping: match again on another column pair (earlier decisions are dropped). */
  const mapColumns = useCallback((columns: ColumnPair) => run(false, columns), [run]);

  /** The way back from Skip: match again with the same columns; earlier decisions are kept. */
  const undoSkip = useCallback(() => run(false, undefined, true), [run]);

  return { state, decide, mapColumns, undoSkip, skip: () => run(true), retry: () => run(false) };
}
