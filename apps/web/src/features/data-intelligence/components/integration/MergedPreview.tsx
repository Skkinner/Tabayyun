// MergedPreview — first rows of the linked table (WBS 3.5.2 · Member 3). Personal data arrives masked.
import { useTranslations } from "next-intl";

import type { IntegrationResult } from "@/contracts/data";

import { previewColumns } from "./integration-utils";

export function MergedPreview({ rows }: { rows: IntegrationResult["mergedPreview"] }) {
  const t = useTranslations("data.integration");
  const cols = previewColumns(rows);
  if (rows.length === 0) return <p className="text-sm text-muted">{t("noPreview")}</p>;
  return (
    <div className="overflow-x-auto rounded-lg border bg-surface">
      <table className="w-full text-sm">
        <caption className="sr-only">{t("previewTitle")}</caption>
        <thead className="bg-background text-xs uppercase tracking-wide text-muted">
          <tr>
            {cols.map((c) => (
              <th key={c} scope="col" className={`whitespace-nowrap p-2 text-start font-mono ${c.startsWith("ref_") ? "text-primary" : ""}`} dir="ltr">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-t">
              {cols.map((c) => (
                <td key={c} className="whitespace-nowrap p-2" dir="auto">
                  {r[c] === null || r[c] === undefined ? "" : String(r[c])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
