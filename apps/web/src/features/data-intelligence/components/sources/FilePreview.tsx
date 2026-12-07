// FilePreview — the first rows of an uploaded file (WBS 3.3.1 · Member 3).
// Built from the sample values the API returns per column (live mode = real rows of the file).
// Personal-data columns never show values: "•••".
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export const PREVIEW_ROWS = 5;
export const MASK = "•••";

/** Rows × columns of preview cells; PII masked, missing samples empty. */
export function previewRows(dataset: Dataset, limit = PREVIEW_ROWS): string[][] {
  const cols = dataset.schema.columns;
  const depth = Math.min(limit, Math.max(0, ...cols.map((c) => c.sample.length)));
  return Array.from({ length: depth }, (_, r) => cols.map((c) => (c.pii ? MASK : (c.sample[r] ?? ""))));
}

export function FilePreview({ dataset }: { dataset: Dataset }) {
  const t = useTranslations("data.sources");
  const rows = previewRows(dataset);
  const cols = dataset.schema.columns;
  if (rows.length === 0) return <p className="text-sm text-muted">{t("previewEmpty")}</p>;
  return (
    <div className="space-y-1">
      <div className="overflow-x-auto rounded-lg border bg-surface">
        <table className="w-full text-sm">
          <caption className="sr-only">{t("previewCaption", { file: dataset.fileName })}</caption>
          <thead className="bg-background text-xs uppercase tracking-wide text-muted">
            <tr>
              {cols.map((c) => (
                <th key={c.name} scope="col" className="whitespace-nowrap p-2 text-start font-mono" dir="ltr">
                  {c.name}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, r) => (
              <tr key={r} className="border-t">
                {row.map((cell, c) => (
                  <td key={c} className="whitespace-nowrap p-2" dir="auto">
                    {cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted">
        {t("previewNote", { shown: rows.length, rows: dataset.rowCount })}
      </p>
    </div>
  );
}
