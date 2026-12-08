// PiiBadge — personal-data status of an uploaded file (WBS 3.3.1 · Member 3).
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export function PiiBadge({ status }: { status: Dataset["piiStatus"] }) {
  const t = useTranslations("data.sources.pii");
  const tone = status === "found" ? "bg-warning/10 text-warning" : "bg-text/5 text-muted";
  return <span className={`rounded px-2 py-0.5 text-xs ${tone}`}>{t(status)}</span>;
}
