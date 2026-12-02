"use client";
// /projects/[id]/integration — placeholder inside ModuleShell (WBS 3.1.2 · Member 3). Built later in the sprint.
import { useTranslations } from "next-intl";
import { use } from "react";

import { DataPageShell } from "@/features/data-intelligence";

export default function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const t = useTranslations("data.pages");
  return (
    <DataPageShell projectId={id} page="integration">
      <p className="text-sm text-muted-foreground">{t("comingSoon")}</p>
    </DataPageShell>
  );
}
