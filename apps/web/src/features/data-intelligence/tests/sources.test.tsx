// WBS 3.3.1 · upload validation (type, size) and Start Analysis rules.
import { describe, expect, it } from "vitest";

import type { UploadItem } from "../components/sources/FileCard";
import { MAX_BYTES, validateFile } from "../components/sources/UploadZone";
import { canStartAnalysis, uploadEvent } from "../hooks/useDatasets";

const item = (status: UploadItem["status"]): UploadItem => ({ key: status, fileName: "f.csv", sizeBytes: 1, status });

describe("validateFile", () => {
  it("accepts csv, xlsx and pdf, any case", () => {
    expect(validateFile({ name: "visits.csv", size: 10 })).toEqual({ ok: true, kind: "csv" });
    expect(validateFile({ name: "Visits.XLSX", size: 10 })).toEqual({ ok: true, kind: "xlsx" });
    expect(validateFile({ name: "yearbook.pdf", size: 10 })).toEqual({ ok: true, kind: "pdf" });
  });

  it("rejects other types with UNSUPPORTED_FILE", () => {
    expect(validateFile({ name: "visits.numbers", size: 10 })).toEqual({ ok: false, error: "UNSUPPORTED_FILE" });
    expect(validateFile({ name: "no-extension", size: 10 })).toEqual({ ok: false, error: "UNSUPPORTED_FILE" });
  });

  it("rejects files over 25 MB with FILE_TOO_LARGE", () => {
    expect(validateFile({ name: "big.csv", size: MAX_BYTES + 1 })).toEqual({ ok: false, error: "FILE_TOO_LARGE" });
  });
});

describe("canStartAnalysis", () => {
  it("needs at least one uploaded file", () => {
    expect(canStartAnalysis([])).toBe(false);
    expect(canStartAnalysis([item("uploaded")])).toBe(true);
  });

  it("is disabled while a file uploads or has failed", () => {
    expect(canStartAnalysis([item("uploaded"), item("uploading")])).toBe(false);
    expect(canStartAnalysis([item("uploaded"), item("failed")])).toBe(false);
  });
});

describe("uploadEvent (Watch-Me-Work)", () => {
  it("records a finished upload as a profiling AgentEvent", () => {
    const dataset = { rowCount: 3412, columnCount: 9, origin: "simulated" } as never;
    const e = uploadEvent("p1", "visits.csv", { ok: true, data: dataset, origin: "simulated", requestId: "r" } as never);
    expect(e).toMatchObject({ agent: "profiling", scope: { projectId: "p1" }, action: "dataset_uploaded", status: "succeeded", simulated: true });
    expect(e.message).toBe("visits.csv: 3412 rows, 9 columns");
  });

  it("records a failed upload", () => {
    const e = uploadEvent("p1", "x.numbers", { ok: false, error: { code: "UNSUPPORTED_FILE", message: "" }, requestId: "r" } as never);
    expect(e).toMatchObject({ action: "upload_failed", status: "failed", message: "x.numbers: UNSUPPORTED_FILE" });
  });
});
