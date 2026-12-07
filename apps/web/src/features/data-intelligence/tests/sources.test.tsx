// WBS 3.3.1 · upload validation, Start Analysis rules, upload progress, OCR status and preview.
import { describe, expect, it } from "vitest";

import type { Dataset } from "@/contracts/data";

import type { UploadItem } from "../components/sources/FileCard";
import { MASK, PREVIEW_ROWS, previewRows } from "../components/sources/FilePreview";
import { showsOcr } from "../components/sources/OcrStatus";
import { clampPercent } from "../components/sources/UploadProgress";
import { MAX_BYTES, validateFile } from "../components/sources/UploadZone";
import { canStartAnalysis, mergeExisting, previewItem, uploadEvent } from "../hooks/useDatasets";
import datasets from "../mocks/datasets.demo_a.json";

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

// ------------------------------------------------------------------ 3.3.1 · progress, OCR status, preview

const demo = (datasets as unknown as Dataset[])[0];

describe("clampPercent", () => {
  it("rounds and keeps 0–100", () => {
    expect(clampPercent(42.4)).toBe(42);
    expect(clampPercent(-5)).toBe(0);
    expect(clampPercent(140)).toBe(100);
  });

  it("stays undefined when the size is unknown", () => {
    expect(clampPercent(undefined)).toBeUndefined();
    expect(clampPercent(Number.NaN)).toBeUndefined();
  });
});

describe("showsOcr", () => {
  it("shows the badge for PDFs and for any OCR state other than not_required", () => {
    expect(showsOcr("not_required", "csv")).toBe(false);
    expect(showsOcr("not_required", "pdf")).toBe(true);
    expect(showsOcr("pending", "xlsx")).toBe(true);
  });
});

describe("previewRows", () => {
  it("shows at most PREVIEW_ROWS rows, one cell per column", () => {
    const rows = previewRows(demo);
    expect(rows.length).toBeLessThanOrEqual(PREVIEW_ROWS);
    expect(rows.length).toBeGreaterThan(0);
    for (const row of rows) expect(row).toHaveLength(demo.schema.columns.length);
  });

  it("never shows personal data", () => {
    const pii = demo.schema.columns.map((c, i) => (c.pii ? i : -1)).filter((i) => i >= 0);
    expect(pii.length).toBeGreaterThan(0);
    for (const row of previewRows(demo)) for (const i of pii) expect(row[i]).toBe(MASK);
  });

  it("fills short columns with empty cells", () => {
    const ds = {
      ...demo,
      schema: { columns: [
        { name: "a", type: "string", nullable: false, sample: ["1", "2"] },
        { name: "b", type: "string", nullable: true, sample: ["x"] },
      ] },
    } as unknown as Dataset;
    expect(previewRows(ds)).toEqual([["1", "x"], ["2", ""]]);
  });
});

describe("previewItem", () => {
  const up = (key: string): UploadItem => ({ key, fileName: `${key}.csv`, sizeBytes: 1, status: "uploaded", dataset: demo });

  it("is the picked file, else the first uploaded one", () => {
    const items = [item("uploading"), up("a"), up("b")];
    expect(previewItem(items, "b")?.key).toBe("b");
    expect(previewItem(items, null)?.key).toBe("a");
    expect(previewItem(items, "gone")?.key).toBe("a");
    expect(previewItem([item("failed")], null)).toBeUndefined();
  });
});

describe("mergeExisting (review fix: the page loads the project's files)", () => {
  const all = datasets as unknown as Dataset[];

  it("lists the files already on the server as uploaded", () => {
    const items = mergeExisting([], all);
    expect(items).toHaveLength(all.length);
    expect(items.every((i) => i.status === "uploaded" && i.dataset)).toBe(true);
    expect(canStartAnalysis(items)).toBe(true);
  });

  it("keeps this visit's uploads and never adds a file twice", () => {
    const first = all[0]!;
    const mine: UploadItem = { key: "mine", fileName: first.fileName, sizeBytes: 1, status: "uploaded", dataset: first };
    const items = mergeExisting([mine], all);
    expect(items.filter((i) => i.dataset?.id === first.id)).toHaveLength(1);
    expect(items).toHaveLength(all.length);
  });
});
