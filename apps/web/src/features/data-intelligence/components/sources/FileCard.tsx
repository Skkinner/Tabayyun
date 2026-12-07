// FileCard — one uploaded file: name, size, progress, PII and OCR status, preview / remove / retry (WBS 3.3.1 · Member 3).
import { useTranslations } from "next-intl";
import { CircleAlert, CircleCheck, LoaderCircle } from "lucide-react";

import type { Dataset } from "@/contracts/data";
import { OcrStatus } from "./OcrStatus";
import { PiiBadge } from "./PiiBadge";
import { UploadProgress } from "./UploadProgress";

export type UploadItem = {
  key: string;
  fileName: string;
  sizeBytes: number;
  status: "uploading" | "uploaded" | "failed";
  progress?: number; // 0–100 while uploading
  dataset?: Dataset;
  errorCode?: string;
  file?: File;
};

const KNOWN_ERRORS = ["UNSUPPORTED_FILE", "FILE_TOO_LARGE", "UPLOAD_FAILED", "NOT_FOUND"];

function formatSize(bytes: number): string {
  return bytes >= 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function FileCard({
  item,
  onRemove,
  onRetry,
  onPreview,
  selected = false,
}: {
  item: UploadItem;
  onRemove: () => void;
  onRetry: () => void;
  onPreview?: () => void;
  selected?: boolean;
}) {
  const t = useTranslations("data.sources");
  const d = item.dataset;
  return (
    <li
      className={`space-y-2 rounded-lg border bg-surface p-4 transition-colors ${selected ? "border-primary ring-1 ring-primary" : item.status === "failed" ? "border-error/50" : "border-border hover:border-muted/50"}`}
      aria-busy={item.status === "uploading"}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="flex min-w-0 items-center gap-2">
          {/* State icon; the state itself is in the text below (progress, rows or the error). */}
          {item.status === "uploading" && <LoaderCircle aria-hidden="true" className="size-4 shrink-0 animate-spin text-info motion-reduce:animate-none" />}
          {item.status === "uploaded" && <CircleCheck aria-hidden="true" className="size-4 shrink-0 text-success" />}
          {item.status === "failed" && <CircleAlert aria-hidden="true" className="size-4 shrink-0 text-error" />}
          <span className="truncate font-medium" dir="ltr">{item.fileName}</span>
        </span>
        {d?.origin === "simulated" && <span className="rounded-full border border-dashed border-border px-2 py-0.5 text-xs text-muted">{t("simulated")}</span>}
      </div>
      <p className="text-sm text-muted" dir="ltr">{formatSize(item.sizeBytes)}</p>
      {item.status === "uploading" && <UploadProgress percent={item.progress} fileName={item.fileName} />}
      {item.status === "failed" && (
        <p role="alert" className="text-sm text-error">{t(`errors.${KNOWN_ERRORS.includes(item.errorCode ?? "") ? item.errorCode : "UNKNOWN"}`)}</p>
      )}
      {d && item.status === "uploaded" && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span>{t("rows", { rows: d.rowCount, columns: d.columnCount })}</span>
          <PiiBadge status={d.piiStatus} />
          <OcrStatus status={d.ocrStatus} kind={d.kind} />
        </div>
      )}
      <div className="flex gap-3 text-sm">
        {d && item.status === "uploaded" && onPreview && (
          <button type="button" className="underline" aria-pressed={selected} onClick={onPreview}>
            {t("showPreview")}
          </button>
        )}
        {item.status === "failed" && item.file && (
          <button type="button" className="underline" onClick={onRetry}>{t("retry")}</button>
        )}
        <button type="button" className="text-muted underline" onClick={onRemove}>{t("remove")}</button>
      </div>
    </li>
  );
}
