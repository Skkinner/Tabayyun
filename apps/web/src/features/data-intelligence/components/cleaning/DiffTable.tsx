"use client";
// DiffTable — original / cleaned / side-by-side view of the changed cells (WBS 3.4.2 · Member 3).
// The cleaned view shows approved operations only. Personal data arrives as "•••" from the API.
import { useTranslations } from "next-intl";

import type { CleaningResult } from "@/contracts/data";

import { type DiffView, visibleChanges } from "./cleaning-utils";

export const DIFF_ROWS = 40;

export function DiffTable({ result, view, operationId }: { result: CleaningResult; view: DiffView; operationId?: string }) {
  const t = useTranslations("data.cleaning");
  const rows = visibleChanges(result, view, operationId).slice(0, DIFF_ROWS);
  if (rows.length === 0) return <p className="text-sm text-muted-foreground">{t(view === "cleaned" ? "noApproved" : "noChanges")}</p>;
  const cell = (v: string | null) => (v === null || v === "" ? <span className="text-muted-foreground">{t("empty")}</span> : v);
  return (
    <div className="overflow-x-auto rounded-lg border">
      <table className="w-full text-sm">
        <thead className="bg-muted/50">
          <tr>
            <th scope="col" className="p-2 text-start">{t("row")}</th>
            <th scope="col" className="p-2 text-start">{t("column")}</th>
            {view !== "cleaned" && <th scope="col" className="p-2 text-start">{t("before")}</th>}
            {view !== "original" && <th scope="col" className="p-2 text-start">{t("after")}</th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((c) => (
            <tr key={`${c.operationId}-${c.row}-${c.column}`} className="border-t">
              <td className="p-2 tabular-nums">{c.row}</td>
              <td className="p-2 font-mono" dir="ltr">{c.column}</td>
              {view !== "cleaned" && <td className={`p-2 ${view === "side" ? "bg-red-50 line-through decoration-red-300" : ""}`} dir="auto">{cell(c.before)}</td>}
              {view !== "original" && <td className={`p-2 ${view === "side" ? "bg-emerald-50" : ""}`} dir="auto">{c.after === null ? <span className="text-muted-foreground">{t("removed")}</span> : cell(c.after)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
