"use client";
// /projects/[id]/quality — Data quality (page P08 · WBS 3.3.2 · Member 3).
// Thin page: composes components from features/data-intelligence inside Member 1's ModuleShell.
// Every number comes from the API in live mode (getQuality + getEda); the Demo A fixture in mock mode.
import Link from "next/link";
import { useTranslations } from "next-intl";
import { use, useState } from "react";

import {
  BarList,
  BenchTable,
  DataPageShell,
  DimensionBars,
  IssueTable,
  KpiGrid,
  ScoreCard,
  StatsTable,
  distributionBars,
  getDataService,
  missingBars,
  useQuality,
} from "@/features/data-intelligence";

const DEFAULT_DATASET = "ds_er_visits";

export default function QualityPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ dataset?: string }>;
}) {
  const { id } = use(params);
  const { dataset } = use(searchParams);
  const datasetId = dataset || DEFAULT_DATASET;
  const t = useTranslations("data.quality");
  const state = useQuality(datasetId, id);
  const [column, setColumn] = useState<string | null>(null);

  const actions = (
    <div className="flex flex-wrap gap-2">
      <a
        href={getDataService().reportUrl(datasetId)}
        download
        className="rounded-md border px-4 py-2 text-sm font-medium"
      >
        {t("download")}
      </a>
      <Link
        href={`/projects/${id}/cleaning?dataset=${datasetId}`}
        className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground"
      >
        {t("toCleaning")}
      </Link>
    </div>
  );

  return (
    <DataPageShell projectId={id} page="quality" description={t("subtitle")} actions={actions}>
      {state.status === "loading" && <p className="text-sm text-muted-foreground" aria-busy="true">{t("loading")}</p>}
      {state.status === "error" && (
        <div role="alert" className="space-y-2 text-sm text-destructive">
          <p>{t(state.code === "NOT_FOUND" ? "notFound" : "error")}</p>
          {state.code !== "NOT_FOUND" && (
            <button type="button" onClick={state.reload} className="underline">{t("retry")}</button>
          )}
        </div>
      )}
      {state.status === "ready" && (
        <div className="space-y-6">
          <ScoreCard report={state.report} />
          <KpiGrid report={state.report} />
          <DimensionBars report={state.report} />

          {state.eda && (
            <div className="grid gap-6 rounded-lg border p-5 lg:grid-cols-2">
              <BarList title={t("missingTitle")} bars={missingBars(state.eda, state.report.rows)} />
              {Object.keys(state.eda.categories).length > 0 && (
                <div className="space-y-2">
                  <label className="flex items-center gap-2 text-sm">
                    <span>{t("distributionOf")}</span>
                    <select
                      className="rounded-md border bg-background px-2 py-1 font-mono"
                      dir="ltr"
                      value={column ?? Object.keys(state.eda.categories)[0]}
                      onChange={(e) => setColumn(e.target.value)}
                    >
                      {Object.keys(state.eda.categories).map((c) => (
                        <option key={c} value={c}>{c}</option>
                      ))}
                    </select>
                  </label>
                  <BarList
                    title={t("distributionTitle")}
                    bars={distributionBars(state.eda, column ?? Object.keys(state.eda.categories)[0] ?? "")}
                  />
                </div>
              )}
            </div>
          )}

          {state.eda && <StatsTable eda={state.eda} />}
          <IssueTable issues={state.report.issues} />
          {state.bench && <BenchTable results={state.bench} />}
        </div>
      )}
    </DataPageShell>
  );
}
