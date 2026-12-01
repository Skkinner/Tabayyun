"use client";
// /projects/[id]/integration — skeleton (WBS 3.1.2 · Member 3). Built in WBS 3.5.2.
import { useTranslations } from "next-intl";

export default function Page() {
  const t = useTranslations("data.pages");
  return (
    <section className="mx-auto w-full max-w-6xl space-y-2 p-6">
      <h1 className="text-2xl font-semibold">{t("integration")}</h1>
      <p className="text-sm text-muted-foreground">{t("comingSoon")}</p>
    </section>
  );
}
