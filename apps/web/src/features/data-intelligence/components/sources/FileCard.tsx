// FileCard — one uploaded file: name, size, type, status, PII, remove / retry (WBS 3.3.1 · Member 3).
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";
import { PiiBadge } from "./PiiBadge";

export type UploadItem = {
  key: string;
  fileName: string;
  sizeBytes: number;
  status: "uploading" | "uploaded" | "failed";
  dataset?: Dataset;
  errorCode?: string;
  file?: File;
};

const KNOWN_ERRORS = ["UNSUPPORTED_FILE", "FILE_TOO_LARGE", "UPLOAD_FAILED", "NOT_FOUND"];

function formatSize(bytes: number): string {
  return bytes >= 1024 * 1024 ? `${(bytes / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(bytes / 1024))} KB`;
}

export function FileCard({ item, onRemove, onRetry }: { item: UploadItem; onRemove: () => void; onRetry: () => void }) {
  const t = useTranslations("data.sources");
  const d = item.dataset;
  return (
    <li className="space-y-2 rounded-lg border p-4" aria-busy={item.status === "uploading"}>
      <div className="flex items-center justify-between gap-2">
        <span className="truncate font-medium" dir="ltr">{item.fileName}</span>
        {d?.origin === "simulated" && <span className="rounded bg-muted px-2 py-0.5 text-xs">{t("simulated")}</span>}
      </div>
      <p className="text-sm text-muted-foreground" dir="ltr">{formatSize(item.sizeBytes)}</p>
      {item.status === "uploading" && <p className="text-sm">{t("uploading")}</p>}
      {item.status === "failed" && (
        <p role="alert" className="text-sm text-destructive">{t(`errors.${KNOWN_ERRORS.includes(item.errorCode ?? "") ? item.errorCode : "UNKNOWN"}`)}</p>
      )}
      {d && item.status === "uploaded" && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span>{t("rows", { rows: d.rowCount, columns: d.columnCount })}</span>
          <PiiBadge status={d.piiStatus} />
        </div>
      )}
      <div className="flex gap-3 text-sm">
        {item.status === "failed" && item.file && (
          <button type="button" className="underline" onClick={onRetry}>{t("retry")}</button>
        )}
        <button type="button" className="text-muted-foreground underline" onClick={onRemove}>{t("remove")}</button>
      </div>
    </li>
  );
}
