// SourcePicker — which two uploaded datasets to link (WBS 3.5.2 · Member 3).
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

export function SourcePicker({
  datasets,
  left,
  right,
  onChange,
}: {
  datasets: Dataset[];
  left: string;
  right: string;
  onChange: (side: "left" | "right", id: string) => void;
}) {
  const t = useTranslations("data.integration");
  const usable = datasets.filter((d) => d.uploadStatus === "uploaded");
  const select = (side: "left" | "right", value: string) => (
    <label className="flex flex-col gap-1 text-sm">
      <span className="text-muted-foreground">{t(side === "left" ? "leftSource" : "rightSource")}</span>
      <select
        value={value}
        onChange={(e) => onChange(side, e.target.value)}
        className="rounded-md border bg-background px-2 py-1.5"
      >
        {usable.map((d) => (
          <option key={d.id} value={d.id} disabled={d.id === (side === "left" ? right : left)}>
            {d.name}
          </option>
        ))}
      </select>
    </label>
  );
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {select("left", left)}
      {select("right", right)}
    </div>
  );
}
