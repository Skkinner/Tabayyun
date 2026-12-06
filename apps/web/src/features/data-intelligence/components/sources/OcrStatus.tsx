// OcrStatus — whether a PDF still needs text recognition (WBS 3.3.1 · Member 3).
// CSV and Excel files show nothing (not_required). Full OCR (PaddleOCR) lands with 3.7.1 on Saturday.
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export const OCR_TONE: Record<Dataset["ocrStatus"], string> = {
  not_required: "bg-muted text-muted-foreground",
  pending: "bg-sky-100 text-sky-900",
  done: "bg-emerald-100 text-emerald-900",
  failed: "bg-red-100 text-red-900",
};

export function showsOcr(status: Dataset["ocrStatus"], kind?: Dataset["kind"]): boolean {
  return kind === "pdf" || status !== "not_required";
}

export function OcrStatus({ status, kind }: { status: Dataset["ocrStatus"]; kind?: Dataset["kind"] }) {
  const t = useTranslations("data.sources.ocr");
  if (!showsOcr(status, kind)) return null;
  return (
    <span className={`rounded px-2 py-0.5 text-xs ${OCR_TONE[status]}`} title={t(`${status}Hint`)}>
      {t(status)}
    </span>
  );
}
