// RelationshipDiagram — the two tables and the join keys between them, as SVG (WBS 3.5.2 · Member 3).
// Drawn left-to-right in both languages (a diagram, not text). The page is dir="rtl", and SVG text
// inherits CSS `direction`, so the SVG sets style direction: ltr itself (React's SVG types have no `dir`);
// otherwise labels anchor on the wrong side.
import { useTranslations } from "next-intl";

import type { Dataset } from "@/contracts/data";

import type { KeyPair } from "./integration-utils";

const W = 640;
const BOX_W = 220;
const ROW_H = 22;
const HEAD_H = 30;
const RIGHT_X = W - BOX_W - 10;

export function RelationshipDiagram({ left, right, keys }: { left: Dataset; right: Dataset; keys: KeyPair[] }) {
  const t = useTranslations("data.integration");
  const lcols = left.schema.columns.map((c) => c.name);
  const rcols = right.schema.columns.map((c) => c.name);
  const height = HEAD_H + Math.max(lcols.length, rcols.length) * ROW_H + 20;
  const y = (i: number) => HEAD_H + i * ROW_H + ROW_H / 2 + 6;
  const box = (x: number, title: string, cols: string[], keyed: Set<string>) => (
    <g>
      <rect x={x} y={6} width={BOX_W} height={HEAD_H + cols.length * ROW_H} rx={8} className="fill-background stroke-border" />
      <rect x={x} y={6} width={BOX_W} height={HEAD_H - 4} rx={8} className="fill-muted" />
      <text x={x + BOX_W / 2} y={6 + 18} textAnchor="middle" direction="ltr" className="fill-foreground text-[12px] font-semibold">
        {title}
      </text>
      {cols.map((c, i) => (
        <text key={c} x={x + 12} y={y(i) + 4} textAnchor="start" direction="ltr" className={`font-mono text-[11px] ${keyed.has(c) ? "fill-primary font-bold" : "opacity-75"}`} fill={keyed.has(c) ? undefined : "currentColor"}>
          {keyed.has(c) ? "🔑 " : ""}
          {c}
        </text>
      ))}
    </g>
  );
  return (
    <figure className="space-y-1">
      <svg
        viewBox={`0 0 ${W} ${height}`}
        className="w-full max-w-2xl"
        role="img"
        aria-label={t("diagramLabel", { left: left.name, right: right.name })}
        style={{ direction: "ltr", unicodeBidi: "isolate" }}
      >
        {keys.map((k) => {
          const li = lcols.indexOf(k.left);
          const ri = rcols.indexOf(k.right);
          if (li < 0 || ri < 0) return null;
          const x1 = 10 + BOX_W;
          const x2 = RIGHT_X;
          return (
            <path
              key={`${k.left}-${k.right}`}
              d={`M ${x1} ${y(li)} C ${x1 + 80} ${y(li)}, ${x2 - 80} ${y(ri)}, ${x2} ${y(ri)}`}
              className={`fill-none ${k.reason === "api" ? "stroke-primary" : "stroke-amber-400"}`}
              strokeWidth={k.reason === "api" ? 2.5 : 1.5}
              strokeDasharray={k.reason === "api" ? undefined : "5 4"}
            />
          );
        })}
        {box(10, left.name, lcols, new Set(keys.map((k) => k.left)))}
        {box(RIGHT_X, right.name, rcols, new Set(keys.map((k) => k.right)))}
      </svg>
      <figcaption className="text-xs text-muted-foreground">{t("diagramNote")}</figcaption>
    </figure>
  );
}
