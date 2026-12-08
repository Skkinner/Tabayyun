"use client";
// useDatasets — upload list state for the Data sources page (WBS 3.3.1 · Member 3).
import { useCallback, useEffect, useState } from "react";

import type { AgentEvent, Dataset } from "@/contracts";
import { emitAgentEvent } from "@/lib/agent-events";

import type { UploadItem } from "../components/sources/FileCard";
import { validateFile } from "../components/sources/UploadZone";
import { getDataService, type DataService } from "../services/data.service";

/** The AgentEvent for one finished upload (pure, so it is unit-tested). */
export function uploadEvent(
  projectId: string,
  fileName: string,
  res: Awaited<ReturnType<DataService["uploadDataset"]>>,
): Omit<AgentEvent, "id" | "at"> {
  return {
    agent: "profiling",
    scope: { projectId },
    action: res.ok ? "dataset_uploaded" : "upload_failed",
    status: res.ok ? "succeeded" : "failed",
    message: res.ok ? `${fileName}: ${res.data.rowCount} rows, ${res.data.columnCount} columns` : `${fileName}: ${res.error.code}`,
    simulated: !res.ok || res.data.origin === "simulated",
  };
}

export function canStartAnalysis(items: UploadItem[]): boolean {
  return items.some((i) => i.status === "uploaded") && !items.some((i) => i.status !== "uploaded");
}

/** The file shown in the preview: the one picked, else the first uploaded one. */
export function previewItem(items: UploadItem[], key: string | null): UploadItem | undefined {
  const uploaded = items.filter((i) => i.status === "uploaded" && i.dataset);
  return uploaded.find((i) => i.key === key) ?? uploaded[0];
}

/**
 * The project's files already on the server, added to the list once (review fix: the page used to
 * start empty, so Demo A looked empty and uploads disappeared after a refresh). Files uploaded in
 * this visit are kept; a file already in the list is not added twice.
 */
export function mergeExisting(items: UploadItem[], datasets: Dataset[]): UploadItem[] {
  const known = new Set(items.map((i) => i.dataset?.id).filter(Boolean));
  const existing: UploadItem[] = datasets
    .filter((d) => !known.has(d.id))
    .map((d): UploadItem => ({ key: `ds-${d.id}`, fileName: d.fileName, sizeBytes: d.sizeBytes, status: "uploaded", progress: 100, dataset: d }));
  return [...existing, ...items];
}

export function useDatasets(projectId: string) {
  const [items, setItems] = useState<UploadItem[]>([]);
  const [previewKey, setPreviewKey] = useState<string | null>(null);
  const service = getDataService();

  useEffect(() => {
    let alive = true;
    void service.listDatasets(projectId).then((res) => {
      if (alive && res.ok) setItems((prev) => mergeExisting(prev, res.data));
    });
    return () => {
      alive = false;
    };
  }, [projectId, service]); // service is the same object (mock or API) on every render


  const upload = useCallback(
    async (file: File, key = `${file.name}-${Date.now()}`) => {
      const check = validateFile(file);
      if (!check.ok) {
        setItems((prev) => [...prev, { key, fileName: file.name, sizeBytes: file.size, status: "failed", errorCode: check.error }]);
        return;
      }
      setItems((prev) => [
        ...prev.filter((i) => i.key !== key),
        { key, fileName: file.name, sizeBytes: file.size, status: "uploading", progress: 0, file },
      ]);
      const onProgress = (percent: number) =>
        setItems((prev) => prev.map((i) => (i.key === key && i.status === "uploading" ? { ...i, progress: percent } : i)));
      const res = await service.uploadDataset(projectId, file, onProgress);
      emitAgentEvent(uploadEvent(projectId, file.name, res)); // Watch-Me-Work drawer (shared release 0.1)
      setItems((prev) =>
        prev.map((i) =>
          i.key !== key
            ? i
            : res.ok
              ? { ...i, status: "uploaded", progress: 100, dataset: res.data }
              : { ...i, status: "failed", errorCode: res.error.code },
        ),
      );
    },
    [projectId, service],
  );

  return {
    items,
    addFiles: (files: File[]) => files.forEach((f) => void upload(f)),
    retry: (key: string) => {
      const item = items.find((i) => i.key === key);
      if (item?.file) void upload(item.file, key);
    },
    remove: (key: string) => setItems((prev) => prev.filter((i) => i.key !== key)),
    firstDataset: items.find((i) => i.status === "uploaded")?.dataset,
    preview: previewItem(items, previewKey),
    setPreview: setPreviewKey,
    canStart: canStartAnalysis(items),
  };
}
