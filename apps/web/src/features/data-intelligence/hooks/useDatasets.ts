"use client";
// useDatasets — upload list state for the Data sources page (WBS 3.3.1 · Member 3).
import { useCallback, useState } from "react";

import type { AgentEvent } from "@/contracts";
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

export function useDatasets(projectId: string) {
  const [items, setItems] = useState<UploadItem[]>([]);
  const service = getDataService();

  const upload = useCallback(
    async (file: File, key = `${file.name}-${Date.now()}`) => {
      const check = validateFile(file);
      if (!check.ok) {
        setItems((prev) => [...prev, { key, fileName: file.name, sizeBytes: file.size, status: "failed", errorCode: check.error }]);
        return;
      }
      setItems((prev) => [
        ...prev.filter((i) => i.key !== key),
        { key, fileName: file.name, sizeBytes: file.size, status: "uploading", file },
      ]);
      const res = await service.uploadDataset(projectId, file);
      emitAgentEvent(uploadEvent(projectId, file.name, res)); // Watch-Me-Work drawer (shared release 0.1)
      setItems((prev) =>
        prev.map((i) =>
          i.key !== key
            ? i
            : res.ok
              ? { ...i, status: "uploaded", dataset: res.data }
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
    canStart: canStartAnalysis(items),
  };
}
