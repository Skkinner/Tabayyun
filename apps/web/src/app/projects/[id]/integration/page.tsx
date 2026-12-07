"use client";
// /projects/[id]/integration — Data integration (page P10 · WBS 3.5.2 · Member 3).
// Pick two datasets, see the suggested keys and the relationship diagram, decide the uncertain
// matches, check the unmatched list and the merged preview, or skip. Continue is enabled only when
// no match is left undecided (or the step was skipped).
import Link from "next/link";
import { useTranslations } from "next-intl";
import { use, useEffect, useMemo, useState } from "react";

import type { Dataset } from "@/contracts/data";
import {
  ColumnMapping,
  DataPageShell,
  MatchReview,
  MergedPreview,
  RelationshipDiagram,
  SourcePicker,
  canContinue,
  counts,
  getDataService,
  suggestKeys,
  useIntegration,
} from "@/features/data-intelligence";
import { stageRoute } from "@/lib/routes";

const DEFAULT_LEFT = "ds_er_visits";
const DEFAULT_RIGHT = "ds_hospitals";

export default function IntegrationPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ dataset?: string }>;
}) {
  const { id } = use(params);
  const { dataset } = use(searchParams);
  const t = useTranslations("data.integration");
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [left, setLeft] = useState(dataset || DEFAULT_LEFT);
  const [right, setRight] = useState(DEFAULT_RIGHT);
  const { state, decide, mapColumns, undoSkip, skip, retry } = useIntegration(id, left, right);

  useEffect(() => {
    let alive = true;
    getDataService()
      .listDatasets(id)
      .then((res) => {
        if (alive && res.ok) setDatasets(res.data);
      });
    return () => {
      alive = false;
    };
  }, [id]);

  const leftDs = datasets.find((d) => d.id === left);
  const rightDs = datasets.find((d) => d.id === right);
  const keys = useMemo(
    () => suggestKeys(leftDs, rightDs, state.status === "ready" ? state.result.joinKeys : []),
    [leftDs, rightDs, state],
  );
  const ready = state.status === "ready" ? state : null;
  const allowed = ready ? canContinue(ready.result) : false;

  const actions = (
    <div className="flex flex-wrap items-center gap-2">
      <button type="button" onClick={skip} disabled={state.status === "loading" || ready?.saving} className="rounded-md border px-4 py-2 text-sm font-medium disabled:opacity-50">
        {t("skip")}
      </button>
      {allowed ? (
        <Link href={stageRoute(id, "feasibility")} className="rounded-md bg-primary px-4 py-2 text-sm font-medium text-primary-foreground">
          {t("continue")}
        </Link>
      ) : (
        <span aria-disabled="true" className="cursor-not-allowed rounded-md bg-primary/40 px-4 py-2 text-sm font-medium text-primary-foreground" title={t("decideFirst")}>
          {t("continue")}
        </span>
      )}
    </div>
  );

  return (
    <DataPageShell projectId={id} page="integration" description={t("subtitle")} actions={actions}>
      <div className="space-y-6">
        <SourcePicker
          datasets={datasets}
          left={left}
          right={right}
          onChange={(side, value) => (side === "left" ? setLeft(value) : setRight(value))}
        />

        {leftDs && rightDs && (
          <section className="space-y-3 rounded-lg border p-4">
            <h2 className="font-semibold">{t("keysTitle")}</h2>
            {keys.length === 0 ? (
              <p className="text-sm text-muted-foreground">{t("noKeys")}</p>
            ) : (
              <ul className="flex flex-wrap gap-2 text-sm">
                {keys.map((k) => (
                  <li key={`${k.left}-${k.right}`} className={`rounded-md border px-2 py-1 ${k.reason === "api" ? "border-primary" : ""}`}>
                    <code dir="ltr">{k.left} ↔ {k.right}</code> · {t(`keyReason.${k.reason}`)}
                  </li>
                ))}
              </ul>
            )}
            <RelationshipDiagram left={leftDs} right={rightDs} keys={keys} />
          </section>
        )}

        {leftDs && rightDs && ready && !ready.result.skipped && (
          <ColumnMapping
            left={leftDs}
            right={rightDs}
            current={ready.result.joinKeys[0]}
            onApply={mapColumns}
            disabled={ready.saving}
          />
        )}

        {state.status === "idle" && <p className="text-sm text-muted-foreground">{t("pickTwo")}</p>}
        {state.status === "loading" && <p className="text-sm text-muted-foreground" aria-busy="true">{t("loading")}</p>}
        {state.status === "error" && (
          <div role="alert" className="space-y-2 text-sm text-destructive">
            <p>{t(state.code === "NOT_FOUND" ? "notFound" : state.code === "VALIDATION" ? "mappingInvalid" : "error")}</p>
            {state.code === "NOT_FOUND" ? (
              <button type="button" onClick={skip} className="underline">{t("skip")}</button>
            ) : (
              <button type="button" onClick={retry} className="underline">{t("retry")}</button>
            )}
          </div>
        )}

        {ready && ready.result.skipped && (
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border p-4 text-sm">
            <p>{t("skipped")}</p>
            <button type="button" onClick={undoSkip} className="rounded-md border px-3 py-1.5 font-medium">
              {t("undoSkip")}
            </button>
          </div>
        )}

        {ready && !ready.result.skipped && (() => {
          const c = counts(ready.result.matches);
          return (
            <>
              <dl className="grid grid-cols-3 gap-3">
                {(["matched", "review", "unmatched"] as const).map((k) => (
                  <div key={k} className="rounded-lg border p-3">
                    <dt className="text-xs text-muted-foreground">{t(`counts.${k}`)}</dt>
                    <dd className="text-xl font-semibold">{c[k]}</dd>
                  </div>
                ))}
              </dl>
              {!allowed && <p className="text-sm text-amber-700" aria-live="polite">{t("decideFirst")}</p>}
              {ready.saveError && <p role="alert" className="text-sm text-destructive">{t("saveError")}</p>}
              <MatchReview matches={ready.result.matches} onDecide={decide} disabled={ready.saving} />
              <section className="space-y-2">
                <h2 className="font-semibold">{t("previewTitle")}</h2>
                <MergedPreview rows={ready.result.mergedPreview} />
                <p className="text-xs text-muted-foreground">{t("previewNote")}</p>
              </section>
            </>
          );
        })()}
      </div>
    </DataPageShell>
  );
}
