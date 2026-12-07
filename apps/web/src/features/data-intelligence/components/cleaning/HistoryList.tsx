// HistoryList — every decision with its time, newest first (WBS 3.4.2 · Member 3).
import { useLocale, useTranslations } from "next-intl";

import type { CleaningResult } from "@/contracts/data";

export function HistoryList({ result }: { result: CleaningResult }) {
  const t = useTranslations("data.cleaning");
  const locale = useLocale();
  const titles = new Map(result.operations.map((o) => [o.id, o.rule]));
  if (result.history.length === 0) return <p className="text-sm text-muted-foreground">{t("noHistory")}</p>;
  return (
    <ol className="space-y-1 text-sm">
      {[...result.history].reverse().map((h, i) => (
        <li key={`${h.at}-${h.operationId}-${i}`} className="flex flex-wrap gap-2">
          <time className="tabular-nums text-muted-foreground" dateTime={h.at}>
            {new Date(h.at).toLocaleTimeString(locale === "ar" ? "ar-SA-u-nu-latn" : "en", { hour: "2-digit", minute: "2-digit" })}
          </time>
          <span>{t(`history.${h.decision}`)}</span>
          <code dir="ltr" className="text-xs">{h.operationId} · {titles.get(h.operationId)}</code>
        </li>
      ))}
    </ol>
  );
}
