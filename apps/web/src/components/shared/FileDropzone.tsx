/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/FileDropzone.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: FileDropzone: Generic drag-and-drop / browse uploader with per-file validation (type,
 *   size, count) and progress. Modules pass their own limits (data: CSV/XLSX/PDF ≤ 25 MB; WMW images
 *   ≤ 10 MB × 20, video ≤ 200 MB).
 *
 * Responsibilities:
 *   - Generic drag-and-drop / browse uploader with per-file validation (type, size, count) and
 *     progress. Modules pass their own limits (data: CSV/XLSX/PDF ≤ 25 MB; WMW images ≤ 10 MB ×
 *     20, video ≤ 200 MB).
 *   - Purpose (section 12): Drop / browse files.
 *   - Variants: single, multiple, image-only, video-only.
 *   - Appearance: Dashed 2 px border, surface.
 *   - Interaction: Drag over highlight; picker; per-file progress.
 *
 * Implementation Steps:
 *   1. Define the props interface for FileDropzone using types from src/contracts (no local
 *      re-definitions of contract types).
 *   2. Build it from shadcn/ui primitives in components/ui and design tokens (no raw hex
 *      colours, no gradients, one shadow level only on dialogs/drawer).
 *   3. Implement each listed variant and the loading / disabled / error presentations.
 *   4. Use logical CSS (ms-*, me-*, start, end) so RTL needs no overrides; mirror directional
 *      icons only.
 *   5. Take all user-visible text as props or translated keys — no hard-coded strings.
 *   6. Write a render test per variant in EN and AR.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function FileDropzone(props: FileDropzoneProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - src/styles/tokens.css
 *   - src/components/ui primitives
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Progress bar per file.
 *   - Disabled: Disabled when limit reached.
 *   - Error: Inline reason per rejected file.
 *   - Arabic / RTL: Mirrored layout.
 *   - Accessibility: Button-accessible picker; aria-live for results.
 *   - Rejected files show their reason inline and never clear valid files.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of FileDropzone; RTL snapshot; keyboard interaction where
 *     interactive.
 *
 * Integration Notes: Released in a shared release; module owners import it from src/components and
 *   review M1 PRs that change it (≤ 15 min).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import { useLocale, useTranslations } from "next-intl";
import { useId, useRef, useState } from "react";
import { CircleAlert, FileText, UploadCloud, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ProgressBar } from "./ProgressBar";

const MB = 1024 * 1024;

export interface DropzoneFile {
  id: string;
  file: File;
  /** Set by the owner while uploading (0–100). */
  progress?: number;
  status?: "ready" | "uploading" | "uploaded" | "failed";
  /** Already-translated failure reason (e.g. from ErrorCode). */
  error?: string;
}

export type RejectReason = "type" | "size" | "count" | "empty" | "duplicate";

export interface RejectedFile {
  name: string;
  reason: RejectReason;
}

export interface DropzoneLimits {
  /** Lower-case extensions including the dot, e.g. [".csv", ".xlsx"]. */
  accept: readonly string[];
  maxSizeBytes: number;
  /** Defaults to 1 (single) or unlimited when `multiple`. */
  maxFiles?: number;
  multiple?: boolean;
}

/** Module limits from the plan; modules may pass their own. Must match core/storage.py. */
export const dropzonePresets = {
  data: { accept: [".csv", ".xlsx", ".pdf"], maxSizeBytes: 25 * MB, multiple: true },
  images: { accept: [".png", ".jpg", ".jpeg", ".webp"], maxSizeBytes: 10 * MB, maxFiles: 20, multiple: true },
  video: { accept: [".mp4", ".webm"], maxSizeBytes: 200 * MB, maxFiles: 1 },
  supporting: { accept: [".pdf", ".docx", ".xlsx", ".csv", ".txt"], maxSizeBytes: 10 * MB, maxFiles: 5, multiple: true },
} satisfies Record<string, DropzoneLimits>;

const fileKey = (f: File) => `${f.name}:${f.size}:${f.lastModified}`;

/** Splits candidates into accepted and rejected (with a reason) against the limits. Pure. */
export function validateFiles(
  candidates: readonly File[],
  existing: readonly File[],
  limits: DropzoneLimits,
): { accepted: File[]; rejected: RejectedFile[] } {
  const max = limits.maxFiles ?? (limits.multiple ? Number.POSITIVE_INFINITY : 1);
  const seen = new Set(existing.map(fileKey));
  const accepted: File[] = [];
  const rejected: RejectedFile[] = [];
  for (const file of candidates) {
    const dot = file.name.lastIndexOf(".");
    const ext = dot >= 0 ? file.name.slice(dot).toLowerCase() : "";
    let reason: RejectReason | null = null;
    if (!limits.accept.includes(ext)) reason = "type";
    else if (file.size === 0) reason = "empty";
    else if (file.size > limits.maxSizeBytes) reason = "size";
    else if (seen.has(fileKey(file))) reason = "duplicate";
    else if (existing.length + accepted.length >= max) reason = "count";
    if (reason) rejected.push({ name: file.name, reason });
    else {
      accepted.push(file);
      seen.add(fileKey(file));
    }
  }
  return { accepted, rejected };
}

export function formatBytes(bytes: number, locale: string): string {
  const units = ["B", "KB", "MB", "GB"];
  let value = bytes;
  let unit = 0;
  while (value >= 1024 && unit < units.length - 1) {
    value /= 1024;
    unit += 1;
  }
  // Western digits in the UI by default (design system), also in Arabic.
  const n = new Intl.NumberFormat(locale, { maximumFractionDigits: unit === 0 ? 0 : 1, numberingSystem: "latn" });
  return `${n.format(value)} ${units[unit]}`;
}

let counter = 0;
const newId = () => `file_${Date.now().toString(36)}_${(counter++).toString(36)}`;

export interface FileDropzoneProps extends DropzoneLimits {
  /** Accepted files (controlled). */
  value: DropzoneFile[];
  onChange: (files: DropzoneFile[]) => void;
  /** Shown in the hint, e.g. "CSV, Excel or PDF"; defaults to the extensions. */
  acceptLabel?: string;
  disabled?: boolean;
  className?: string;
}

/**
 * Drag-and-drop or browse uploader with per-file validation and progress. Rejected files are
 * listed with their reason and never remove valid ones; results are announced politely.
 */
export function FileDropzone({
  value,
  onChange,
  accept,
  maxSizeBytes,
  maxFiles,
  multiple = false,
  acceptLabel,
  disabled,
  className,
}: FileDropzoneProps) {
  const t = useTranslations("platform.dropzone");
  const locale = useLocale();
  const inputRef = useRef<HTMLInputElement>(null);
  const hintId = useId();
  const [dragging, setDragging] = useState(false);
  const [rejected, setRejected] = useState<RejectedFile[]>([]);
  const [announcement, setAnnouncement] = useState("");

  const limit = maxFiles ?? (multiple ? Number.POSITIVE_INFINITY : 1);
  const full = value.length >= limit;
  const inactive = disabled || full;
  const size = formatBytes(maxSizeBytes, locale);
  const types = acceptLabel ?? accept.map((e) => e.slice(1).toUpperCase()).join(", ");

  function add(list: FileList | null) {
    if (!list || inactive) return;
    const { accepted, rejected: bad } = validateFiles(Array.from(list), value.map((f) => f.file), {
      accept,
      maxSizeBytes,
      maxFiles,
      multiple,
    });
    setRejected(bad);
    setAnnouncement(t("results", { added: accepted.length, rejected: bad.length }));
    if (accepted.length) {
      onChange([...value, ...accepted.map((file) => ({ id: newId(), file, status: "ready" as const }))]);
    }
  }

  function reasonText(reason: RejectReason): string {
    if (reason === "size") return t("reasons.size", { size });
    if (reason === "count") return t("reasons.count", { count: limit });
    return t(`reasons.${reason}`);
  }

  return (
    <div className={cn("flex flex-col gap-3", className)}>
      <div
        onDragOver={(e) => {
          e.preventDefault();
          if (!inactive) setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          add(e.dataTransfer.files);
        }}
        aria-disabled={inactive || undefined}
        className={cn(
          "flex flex-col items-center gap-2 rounded-lg border-2 border-dashed border-border bg-surface px-6 py-8 text-center transition-colors hover:border-muted/50",
          dragging && "border-primary bg-primary/5",
          inactive && "opacity-60",
        )}
      >
        <UploadCloud aria-hidden className="size-8 text-muted" />
        {full ? (
          <p className="text-sm font-medium">{t("limitReached")}</p>
        ) : (
          <p className="text-sm">
            {t("prompt")}{" "}
            <Button
              variant="link"
              className="h-auto p-0"
              disabled={inactive}
              aria-describedby={hintId}
              onClick={() => inputRef.current?.click()}
            >
              {t("browse")}
            </Button>
          </p>
        )}
        <p id={hintId} className="text-xs text-muted">
          {Number.isFinite(limit) && limit > 1
            ? t("limitsCount", { types, size, count: limit })
            : t("limits", { types, size })}
        </p>
        <input
          ref={inputRef}
          type="file"
          hidden
          multiple={multiple}
          accept={accept.join(",")}
          disabled={inactive}
          onChange={(e) => {
            add(e.target.files);
            e.target.value = ""; // allow picking the same file again after removing it
          }}
        />
      </div>

      <p aria-live="polite" className="sr-only">
        {announcement}
      </p>

      {value.length > 0 && (
        <ul className="flex flex-col gap-2">
          {value.map((item) => (
            <li key={item.id} className="flex flex-col gap-2 rounded-md border border-border bg-surface px-3 py-2">
              <div className="flex items-center gap-3">
                <FileText aria-hidden className="size-4 shrink-0 text-muted" />
                <span className="min-w-0 flex-1 truncate text-sm" dir="auto">
                  {item.file.name}
                </span>
                <span className="shrink-0 text-xs text-muted ltr-isolate">{formatBytes(item.file.size, locale)}</span>
                <Button
                  variant="ghost"
                  size="icon"
                  className="size-8"
                  aria-label={t("remove", { name: item.file.name })}
                  disabled={disabled || item.status === "uploading"}
                  onClick={() => onChange(value.filter((f) => f.id !== item.id))}
                >
                  <X aria-hidden />
                </Button>
              </div>
              {item.status === "uploading" && <ProgressBar value={item.progress} label={item.file.name} />}
              {item.error && <p className="text-xs text-error">{item.error}</p>}
            </li>
          ))}
        </ul>
      )}

      {rejected.length > 0 && (
        <ul className="flex flex-col gap-1" aria-label={t("rejected")}>
          {rejected.map((r, i) => (
            <li key={`${r.name}-${i}`} className="flex items-start gap-2 text-sm text-error">
              <CircleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
              <span>
                <span className="font-medium" dir="auto">
                  {r.name}
                </span>
                : {reasonText(r.reason)}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
