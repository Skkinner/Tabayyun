// UploadProgress — progress bar of one upload (WBS 3.3.1 · Member 3).
// `percent` undefined = the browser gave no size yet: an indeterminate bar.
import { useTranslations } from "next-intl";

/** 0–100, rounded; undefined stays undefined. */
export function clampPercent(percent: number | undefined): number | undefined {
  if (percent === undefined || Number.isNaN(percent)) return undefined;
  return Math.round(Math.min(100, Math.max(0, percent)));
}

export function UploadProgress({ percent, fileName }: { percent?: number; fileName: string }) {
  const t = useTranslations("data.sources");
  const value = clampPercent(percent);
  return (
    <div className="space-y-1">
      <div
        role="progressbar"
        aria-label={t("progressLabel", { file: fileName })}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={value}
        className="h-2 w-full overflow-hidden rounded-full bg-muted"
      >
        <div
          className={`h-full rounded-full bg-primary transition-[width] ${value === undefined ? "w-1/3 animate-pulse" : ""}`}
          style={value === undefined ? undefined : { width: `${value}%` }}
        />
      </div>
      <p className="text-xs text-muted-foreground">
        {value === undefined ? t("uploading") : t("progress", { percent: value })}
      </p>
    </div>
  );
}
