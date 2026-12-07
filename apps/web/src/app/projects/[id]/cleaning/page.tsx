"use client";
// /projects/[id]/cleaning — Cleaning studio (page P09 · WBS 3.4.2 · Member 3).
// Operations with bulk approve for deterministic ones and one-by-one decisions for ambiguous ones,
// original / cleaned / side-by-side view, generated script, history with undo, quality before/after
// and downloads. Rejected and pending operations never reach the cleaned view, the script or the CSV.
import Link from "next/link";
import { useTranslations } from "next-intl";
import { use, useState } from "react";

import {
  DataPageShell,
  DiffTable,
  HistoryList,
  OperationList,
  QualityCompare,
  ScriptViewer,
  countByDecision,
  getDataService,
  pendingDeterministic,
  useCleaning,
  type DiffView,
} from "@/features/data-intelligence";

const DEFAULT_DATASET = "ds_er_visits";
const VIEWS: DiffView[] = ["side", "original", "cleaned"];

export default function CleaningPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ dataset?: string }>;
}) {
  const { id } = use(params);
  const { dataset } = use(searchParams);
  const datasetId = dataset || DEFAULT_DATASET;
  const t = useTranslations("data.cleaning");
  const { state, decide, reload } = useCleaning(datasetId, id);
  const [view, setView] = useState<DiffView>("side");
  const [selected, setSelected] = useState<string | undefined>(undefined);

  const actions = (
    <div className="flex flex-wrap gap-2">
      <a href={getDataService().exportUrl(datasetId, id)} download className="rounded-md border px-4 py-2 text-sm font-medium">
        {t("downloadCsv")}
      </a>
      <Link href={`/projects/${id}/integration?dataset=${datasetId}`} className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground">
        {t("toIntegration")}
      </Link>
    </div>
  );

  return (
    <DataPageShell projectId={id} page="cleaning" description={t("subtitle")} actions={actions}>
      {state.status === "loading" && <p className="text-sm text-muted-foreground" aria-busy="true">{t("loading")}</p>}
      {state.status === "error" && (
        <div role="alert" className="space-y-2 text-sm text-destructive">
          <p>{t(state.code === "NOT_FOUND" ? "notFound" : "error")}</p>
          {state.code !== "NOT_FOUND" && (
            <button type="button" onClick={reload} className="underline">{t("retry")}</button>
          )}
        </div>
      )}
      {state.status === "ready" && (() => {
        const { result, saving, saveError } = state;
        const counts = countByDecision(result.operations);
        const bulk = pendingDeterministic(result.operations);
        return (
          <div className="space-y-6">
            <QualityCompare result={result} />

            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-sm" aria-live="polite">
                {t("counts", { pending: counts.pending, approved: counts.approved, rejected: counts.rejected })}
              </p>
              <button
                type="button"
                disabled={saving || bulk.length === 0}
                onClick={() => decide(bulk.map((o) => ({ operationId: o.id, decision: "approved" })))}
                className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground disabled:opacity-50"
              >
                {t("approveAll", { count: bulk.length })}
              </button>
            </div>
            {saveError && <p role="alert" className="text-sm text-destructive">{t("saveError")}</p>}

            <div className="grid gap-6 lg:grid-cols-[minmax(18rem,26rem)_1fr]">
              <section className="space-y-2">
                <h2 className="font-semibold">{t("operations")}</h2>
                <OperationList
                  result={result}
                  selected={selected}
                  onSelect={(op) => setSelected((cur) => (cur === op ? undefined : op))}
                  onDecide={(op, decision) => decide([{ operationId: op, decision }])}
                  disabled={saving}
                />
              </section>

              <section className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-semibold">{selected ? t("changesOf", { op: selected }) : t("changes")}</h2>
                  <div role="tablist" aria-label={t("view")} className="flex gap-1">
                    {VIEWS.map((v) => (
                      <button
                        key={v}
                        type="button"
                        role="tab"
                        aria-selected={view === v}
                        onClick={() => setView(v)}
                        className={`rounded-md border px-2.5 py-1 text-xs ${view === v ? "bg-primary text-primary-foreground" : ""}`}
                      >
                        {t(`views.${v}`)}
                      </button>
                    ))}
                  </div>
                </div>
                <DiffTable result={result} view={view} operationId={selected} />
                <p className="text-xs text-muted-foreground">{t("diffNote")}</p>
              </section>
            </div>

            <ScriptViewer script={result.script} datasetId={datasetId} />

            <section className="space-y-2">
              <h2 className="font-semibold">{t("historyTitle")}</h2>
              <HistoryList result={result} />
            </section>
          </div>
        );
      })()}
    </DataPageShell>
  );
}
