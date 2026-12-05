"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { ApiError, ApiResponse, DataOrigin } from "@/contracts/common";

export type ResourceStatus = "loading" | "success" | "error";

export interface Resource<T> {
  /** Last good data; kept while a reload is running or after it failed. */
  data: T | undefined;
  origin: DataOrigin | undefined;
  status: ResourceStatus;
  /** The latest failure (cleared by the next success). */
  error: ApiError | undefined;
  /** True while a reload runs after data was already shown. */
  refreshing: boolean;
  reload: () => void;
  /** Local update after an action succeeded (no refetch). */
  setData: (update: (current: T | undefined) => T | undefined) => void;
}

/**
 * Loads one ApiResponse and keeps { data, status, error }. A result that arrives after unmount or
 * after a newer request started is ignored, so a slow first request never overwrites a reload.
 */
export function useResource<T>(load: () => Promise<ApiResponse<T>>): Resource<T> {
  const [state, setState] = useState<{
    data: T | undefined;
    origin: DataOrigin | undefined;
    status: ResourceStatus;
    error: ApiError | undefined;
    refreshing: boolean;
  }>({ data: undefined, origin: undefined, status: "loading", error: undefined, refreshing: false });
  const latest = useRef(0);
  const loadRef = useRef(load);
  loadRef.current = load;

  const run = useCallback(() => {
    const id = ++latest.current;
    setState((s) => ({ ...s, status: s.data === undefined ? "loading" : s.status, refreshing: s.data !== undefined }));
    void loadRef.current().then((res) => {
      if (id !== latest.current) return;
      setState((s) =>
        res.ok
          ? { data: res.data, origin: res.origin, status: "success", error: undefined, refreshing: false }
          : { ...s, status: s.data === undefined ? "error" : "success", error: res, refreshing: false },
      );
    });
  }, []);

  useEffect(() => {
    run();
    return () => {
      latest.current += 1; // unmounted: ignore whatever is still in flight
    };
  }, [run]);

  const setData = useCallback(
    (update: (current: T | undefined) => T | undefined) => setState((s) => ({ ...s, data: update(s.data) })),
    [],
  );

  return { ...state, reload: run, setData };
}
