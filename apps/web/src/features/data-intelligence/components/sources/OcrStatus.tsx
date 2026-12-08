// OcrStatus — whether a PDF still needs text recognition (WBS 3.3.1 · Member 3).
// CSV and Excel files show nothing (not_required). Full OCR (PaddleOCR) lands with 3.7.1 on Saturday.
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export const OCR_TONE: Record<Dataset["ocrStatus"], string> = {
  not_required: "bg-text/5 text-muted",
  pending: "bg-info/10 text-info",
  done: "bg-success/10 text-success",
  failed: "bg-error/10 text-error",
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
