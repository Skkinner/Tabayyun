// BarList — horizontal bar chart in plain HTML (WBS 3.3.2 · Member 3).
// Bars start at the inline start, so they grow from the right in Arabic (RTL mirrored by the browser).
import { useLocale } from "next-intl";

import { type Bar, formatNumber } from "./quality-utils";

export function BarList({ bars, title, unit = "" }: { bars: Bar[]; title: string; unit?: string }) {
  const locale = useLocale();
  return (
    <figure className="space-y-2">
      <figcaption className="text-sm font-semibold">{title}</figcaption>
      <ul className="space-y-1.5">
        {bars.map((b) => (
          <li key={b.label} className="grid grid-cols-[minmax(6rem,12rem)_1fr_auto] items-center gap-2 text-sm">
            <span className="truncate" dir="auto" title={b.label}>{b.label}</span>
            <span className="h-2.5 rounded-full bg-muted" aria-hidden="true">
              <span className="block h-full rounded-full bg-primary" style={{ width: `${b.percent}%` }} />
            </span>
            <span className="tabular-nums text-muted-foreground">
              {formatNumber(b.value, locale)}
              {unit}
            </span>
          </li>
        ))}
      </ul>
    </figure>
  );
}
