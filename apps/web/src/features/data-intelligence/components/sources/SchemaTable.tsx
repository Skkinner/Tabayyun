// SchemaTable — columns, detected types and sample values of a dataset (WBS 3.3.1 · Member 3).
// PII columns never show their samples.
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export function SchemaTable({ dataset }: { dataset: Dataset }) {
  const t = useTranslations("data.sources");
  return (
    <div className="overflow-x-auto rounded-lg border bg-surface">
      <table className="w-full text-sm">
        <thead className="bg-background text-xs uppercase tracking-wide text-muted">
          <tr>
            <th className="p-2 text-start">{t("column")}</th>
            <th className="p-2 text-start">{t("type")}</th>
            <th className="p-2 text-start">{t("sample")}</th>
          </tr>
        </thead>
        <tbody>
          {dataset.schema.columns.map((c) => (
            <tr key={c.name} className="border-t">
              <td className="p-2 font-mono" dir="ltr">{c.name}</td>
              <td className="p-2">{t(`types.${c.type}`)}</td>
              <td className="p-2">{c.pii ? "•••" : c.sample.join(" · ")}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
