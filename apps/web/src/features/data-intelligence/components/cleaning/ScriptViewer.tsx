"use client";
// ScriptViewer — the generated pandas script, with copy and download (WBS 3.4.2 · Member 3).
import { useTranslations } from "next-intl";
import { useState } from "react";

import { downloadText } from "./cleaning-utils";

export function ScriptViewer({ script, datasetId }: { script: string; datasetId: string }) {
  const t = useTranslations("data.cleaning");
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(script);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };
  return (
    <section className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-semibold">{t("script")}</h2>
        <div className="flex gap-2 text-sm">
          <button type="button" onClick={copy} className="rounded-md border px-3 py-1">
            {copied ? t("copied") : t("copy")}
          </button>
          <button type="button" onClick={() => downloadText(script, `${datasetId}_cleaning.py`)} className="rounded-md border px-3 py-1">
            {t("downloadScript")}
          </button>
        </div>
      </div>
      <pre dir="ltr" className="max-h-96 overflow-auto rounded-lg bg-muted p-3 text-xs leading-relaxed">
        <code>{script}</code>
      </pre>
      <p className="text-xs text-muted-foreground">{t("scriptNote")}</p>
    </section>
  );
}
