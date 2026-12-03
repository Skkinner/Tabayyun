"use client";
// /projects/[id]/data — Data sources (page P07 · WBS 3.1.2, 3.3.1 · Member 3).
// Thin page: composes components from features/data-intelligence inside Member 1's ModuleShell.
import Link from "next/link";
import { useTranslations } from "next-intl";
import { use } from "react";

import { DataPageShell, FileCard, FilePreview, SchemaTable, UploadZone, useDatasets } from "@/features/data-intelligence";

export default function DataSourcesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const t = useTranslations("data");
  const { items, addFiles, retry, remove, firstDataset, preview, setPreview, canStart } = useDatasets(id);

  const start = (
    <Link
      href={`/projects/${id}/quality?dataset=${firstDataset?.id ?? ""}`}
      aria-disabled={!canStart}
      tabIndex={canStart ? 0 : -1}
      className={`rounded-md px-4 py-2 text-sm font-medium ${
        canStart ? "bg-primary text-primary-foreground" : "pointer-events-none bg-muted text-muted-foreground"
      }`}
    >
      {t("sources.start")}
    </Link>
  );

  return (
    <DataPageShell projectId={id} page="data" description={t("sources.subtitle")} actions={start}>
      <div className="space-y-6">
        <UploadZone onFiles={addFiles} />

        {items.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t("sources.empty")}</p>
        ) : (
          <ul className="grid gap-3 sm:grid-cols-2">
            {items.map((it) => (
              <FileCard
                key={it.key}
                item={it}
                selected={it.key === preview?.key}
                onPreview={() => setPreview(it.key)}
                onRemove={() => remove(it.key)}
                onRetry={() => retry(it.key)}
              />
            ))}
          </ul>
        )}

        {preview?.dataset && (
          <section className="space-y-4" aria-live="polite">
            <h2 className="font-semibold">{t("sources.previewTitle", { file: preview.dataset.fileName })}</h2>
            <FilePreview dataset={preview.dataset} />
            <h3 className="text-sm font-semibold">{t("sources.preview")}</h3>
            <SchemaTable dataset={preview.dataset} />
          </section>
        )}

        {!canStart && items.length > 0 && <p className="text-xs text-muted-foreground">{t("sources.startHint")}</p>}
      </div>
    </DataPageShell>
  );
}
