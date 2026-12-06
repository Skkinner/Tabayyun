"use client";
// UnmatchedList — values of the file that found no reference record (WBS 3.5.2 · Member 3).
// Closest first, with the best score, so a person can see if another column mapping would help.
import { useTranslations } from "next-intl";

import type { DatasetMatch } from "@/contracts/data";

import { percent, unmatchedOf } from "./integration-utils";

export function UnmatchedList({ matches }: { matches: DatasetMatch[] }) {
  const t = useTranslations("data.integration");
  const rows = unmatchedOf(matches);
  return (
    <section className="space-y-2">
      <h2 className="font-semibold">{t("unmatchedTitle", { count: rows.length })}</h2>
      {rows.length === 0 ? (
        <p className="text-sm text-muted-foreground">{t("noUnmatched")}</p>
      ) : (
        <>
          <p className="text-sm text-muted-foreground">{t("unmatchedNote")}</p>
          <ul className="divide-y rounded-lg border text-sm">
            {rows.map((m) => (
              <li key={m.id} className="flex items-center justify-between gap-3 p-2">
                <span dir="auto">{m.leftValue}</span>
                <span className="tabular-nums text-xs text-muted-foreground">
                  {t("bestScore")} {percent(m.confidence)}
                </span>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
