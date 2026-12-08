"use client";
// UploadZone — drop or browse CSV, XLSX and PDF files (WBS 3.3.1 · Member 3).
// Local drop zone until Member 1's shared FileDropzone lands (release 0.3); same props then.
import { useTranslations } from "next-intl";
import { useRef, useState } from "react";

export const MAX_BYTES = 25 * 1024 * 1024;
const ALLOWED = ["csv", "xlsx", "pdf"] as const;
export type FileKindExt = (typeof ALLOWED)[number];
export type FileCheck = { ok: true; kind: FileKindExt } | { ok: false; error: "UNSUPPORTED_FILE" | "FILE_TOO_LARGE" };

/** Client-side check; the server checks again. */
export function validateFile(file: { name: string; size: number }): FileCheck {
  const ext = file.name.split(".").pop()?.toLowerCase() ?? "";
  if (!(ALLOWED as readonly string[]).includes(ext)) return { ok: false, error: "UNSUPPORTED_FILE" };
  if (file.size > MAX_BYTES) return { ok: false, error: "FILE_TOO_LARGE" };
  return { ok: true, kind: ext as FileKindExt };
}

export function UploadZone({ onFiles, disabled = false }: { onFiles: (files: File[]) => void; disabled?: boolean }) {
  const t = useTranslations("data.sources");
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const pick = (list: FileList | null) => list && onFiles(Array.from(list));

  return (
    <div
      role="button"
      tabIndex={0}
      aria-disabled={disabled}
      aria-label={t("dropHint")}
      onClick={() => !disabled && input.current?.click()}
      onKeyDown={(e) => !disabled && (e.key === "Enter" || e.key === " ") && input.current?.click()}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        if (!disabled) pick(e.dataTransfer.files);
      }}
      className={`flex cursor-pointer flex-col items-center gap-2 rounded-lg border-2 border-dashed bg-surface p-10 text-center focus-visible:outline focus-visible:outline-2 ${
        dragging ? "border-primary bg-primary/5" : "border-border"
      }`}
    >
      <p className="font-medium">{t("dropHint")}</p>
      <p className="text-xs text-muted">{t("limits")}</p>
      <input
        ref={input}
        type="file"
        multiple
        accept=".csv,.xlsx,.pdf"
        className="hidden"
        onChange={(e) => {
          pick(e.target.files);
          e.target.value = "";
        }}
      />
    </div>
  );
}
