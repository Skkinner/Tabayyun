"use client";
// ColumnMapping — pick which file column is matched to which reference column, then match again
// (WBS 3.5.2 · Member 3). Personal-data columns are never offered. Sample values help pick.
import { useTranslations } from "next-intl";
import { useEffect, useState } from "react";

import type { Dataset } from "@/contracts/data";

import type { ColumnPair } from "../../services/data.service";
import { mappableColumns } from "./integration-utils";

function ColumnSelect({
  id,
  label,
  dataset,
  value,
  onChange,
  disabled,
}: {
  id: string;
  label: string;
  dataset: Dataset;
  value: string;
  onChange: (v: string) => void;
  disabled: boolean;
}) {
  const t = useTranslations("data.integration");
  const columns = mappableColumns(dataset);
  const chosen = columns.find((c) => c.name === value);
  return (
    <div className="min-w-0 flex-1 space-y-1">
      <label htmlFor={id} className="block text-xs text-muted-foreground">
        {label} · <span dir="auto">{dataset.name}</span>
      </label>
      <select
        id={id}
        value={value}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-md border bg-background px-2 py-1.5 text-sm"
        dir="ltr"
      >
        {columns.map((c) => (
          <option key={c.name} value={c.name}>
            {c.name}
          </option>
        ))}
      </select>
      {chosen && chosen.sample.length > 0 && (
        <p className="truncate text-xs text-muted-foreground" dir="auto">
          {t("mappingSample")}: {chosen.sample.slice(0, 3).join(" · ")}
        </p>
      )}
    </div>
  );
}

export function ColumnMapping({
  left,
  right,
  current,
  onApply,
  disabled,
}: {
  left: Dataset;
  right: Dataset;
  /** The pair the last matching used (result.joinKeys[0]). */
  current: ColumnPair | undefined;
  onApply: (pair: ColumnPair) => void;
  disabled: boolean;
}) {
  const t = useTranslations("data.integration");
  const first = (d: Dataset) => mappableColumns(d)[0]?.name ?? "";
  const [pair, setPair] = useState<ColumnPair>({ left: current?.left ?? first(left), right: current?.right ?? first(right) });

  useEffect(() => {
    if (current) setPair(current);
  }, [current]);

  const changed = !current || pair.left !== current.left || pair.right !== current.right;
  return (
    <section className="space-y-3 rounded-lg border p-4" aria-labelledby="column-mapping-title">
      <div>
        <h2 id="column-mapping-title" className="font-semibold">{t("mappingTitle")}</h2>
        <p className="text-sm text-muted-foreground">{t("mappingNote")}</p>
      </div>
      <div className="flex flex-wrap items-end gap-3">
        <ColumnSelect
          id="map-left"
          label={t("leftSource")}
          dataset={left}
          value={pair.left}
          onChange={(v) => setPair((p) => ({ ...p, left: v }))}
          disabled={disabled}
        />
        <span aria-hidden="true" className="pb-2 text-muted-foreground">↔</span>
        <ColumnSelect
          id="map-right"
          label={t("rightSource")}
          dataset={right}
          value={pair.right}
          onChange={(v) => setPair((p) => ({ ...p, right: v }))}
          disabled={disabled}
        />
        <button
          type="button"
          onClick={() => onApply(pair)}
          disabled={disabled || !changed || !pair.left || !pair.right}
          className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground disabled:opacity-50"
        >
          {t("mappingApply")}
        </button>
      </div>
      {changed && current && <p className="text-xs text-amber-700">{t("mappingWarning")}</p>}
    </section>
  );
}
