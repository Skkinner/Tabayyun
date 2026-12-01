"use client";
// /projects/[id]/data — Data sources (page P07 · WBS 3.1.2, 3.3.1 · Member 3).
// Thin page: composes components from features/data-intelligence. Plain wrapper until
// Member 1's ModuleShell lands; Skeleton / EmptyState / ErrorState swap in with release 0.3.
import Link from "next/link";
import { useTranslations } from "next-intl";
import { use } from "react";

import { FileCard, SchemaTable, UploadZone, useDatasets } from "@/features/data-intelligence";

export default function DataSourcesPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const t = useTranslations("data");
  const { items, addFiles, retry, remove, firstDataset, canStart } = useDatasets(id);

  return (
    <section className="mx-auto w-full max-w-6xl space-y-6 p-6">
      <header className="space-y-1">
        <h1 className="text-2xl font-semibold">{t("pages.data")}</h1>
        <p className="text-sm text-muted-foreground">{t("sources.subtitle")}</p>
      </header>

      <UploadZone onFiles={addFiles} />

      {items.length === 0 ? (
        <p className="text-sm text-muted-foreground">{t("sources.empty")}</p>
      ) : (
        <ul className="grid gap-3 sm:grid-cols-2">
          {items.map((it) => (
            <FileCard key={it.key} item={it} onRemove={() => remove(it.key)} onRetry={() => retry(it.key)} />
          ))}
        </ul>
      )}

      {firstDataset && (
        <div className="space-y-2">
          <h2 className="font-semibold">{t("sources.preview")}</h2>
          <SchemaTable dataset={firstDataset} />
        </div>
      )}

      <div className="flex flex-col items-end gap-1">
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
        {!canStart && items.length > 0 && <p className="text-xs text-muted-foreground">{t("sources.startHint")}</p>}
      </div>
    </section>
  );
}
