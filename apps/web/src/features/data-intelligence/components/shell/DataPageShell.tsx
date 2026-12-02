"use client";
// DataPageShell — Member 1's ModuleShell with the data pages' breadcrumbs (WBS 3.3.1 · Member 3).
// Projects › Project › <page>. Shared release 0.1: ModuleShell props are frozen, so pages keep
// working when AppShell (1.3.1) replaces it.
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { ModuleShell } from "@/components/layout/ModuleShell";

export type DataPage = "data" | "quality" | "cleaning" | "integration";

export function DataPageShell({
  projectId,
  page,
  description,
  actions,
  children,
}: {
  projectId: string;
  page: DataPage;
  description?: string;
  actions?: ReactNode;
  children: ReactNode;
}) {
  const t = useTranslations("data");
  return (
    <ModuleShell
      title={t(`pages.${page}`)}
      description={description}
      actions={actions}
      breadcrumbs={[
        { label: t("nav.projects"), href: "/projects" },
        { label: t("nav.project"), href: `/projects/${projectId}` },
        { label: t(`pages.${page}`) },
      ]}
    >
      {children}
    </ModuleShell>
  );
}
