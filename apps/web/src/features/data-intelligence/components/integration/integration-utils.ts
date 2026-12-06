// Pure helpers for the integration page (WBS 3.5.2 · Member 3). No React here, so they are unit-tested.
import type { Dataset, DatasetMatch, IntegrationResult } from "@/contracts/data";

export type MatchDecision = "accepted" | "rejected";
export type MatchGroup = "review" | "auto" | "decided" | "unmatched";

export function groupOf(m: DatasetMatch): MatchGroup {
  if (m.status === "needs_review") return "review";
  if (m.status === "auto") return "auto";
  if (m.status === "unmatched") return "unmatched";
  return "decided";
}

export function groupMatches(matches: DatasetMatch[]): Record<MatchGroup, DatasetMatch[]> {
  const out: Record<MatchGroup, DatasetMatch[]> = { review: [], auto: [], decided: [], unmatched: [] };
  for (const m of matches) out[groupOf(m)].push(m);
  return out;
}

/** Uncertain matches must all be decided before continuing; skipping always allows it. */
export function canContinue(result: Pick<IntegrationResult, "matches" | "skipped">): boolean {
  return result.skipped || result.matches.every((m) => m.status !== "needs_review");
}

export function counts(matches: DatasetMatch[]): { matched: number; unmatched: number; review: number } {
  let matched = 0;
  let unmatched = 0;
  let review = 0;
  for (const m of matches) {
    if (m.status === "auto" || m.status === "accepted") matched += 1;
    else if (m.status === "needs_review") review += 1;
    else unmatched += 1;
  }
  return { matched, unmatched, review };
}

export type KeyPair = { left: string; right: string; reason: "api" | "name" | "type" };

const words = (name: string) => name.toLowerCase().split(/[^a-z0-9؀-ۿ]+/).filter(Boolean);

/**
 * Suggested join keys. The API's joinKeys come first; then column pairs whose names share a word
 * (hospital ↔ hospital_id, region ↔ region_code). Personal-data columns are never suggested.
 */
export function suggestKeys(left: Dataset | undefined, right: Dataset | undefined, apiKeys: IntegrationResult["joinKeys"] = []): KeyPair[] {
  const out: KeyPair[] = apiKeys.map((k) => ({ ...k, reason: "api" as const }));
  if (!left || !right) return out;
  const taken = new Set(out.map((k) => k.left));
  for (const l of left.schema.columns) {
    if (l.pii || taken.has(l.name)) continue;
    const lw = words(l.name);
    const r = right.schema.columns.find((c) => !c.pii && words(c.name).some((w) => w.length > 2 && lw.includes(w)));
    if (r) {
      out.push({ left: l.name, right: r.name, reason: "name" });
      taken.add(l.name);
    }
  }
  return out;
}

/** Columns of the merged preview: left columns first, then the reference columns (ref_*). */
export function previewColumns(rows: IntegrationResult["mergedPreview"]): string[] {
  const seen: string[] = [];
  for (const row of rows) for (const k of Object.keys(row)) if (!seen.includes(k)) seen.push(k);
  return [...seen.filter((k) => !k.startsWith("ref_")), ...seen.filter((k) => k.startsWith("ref_"))];
}

export function percent(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}

/** Columns a person may pick as a join key: personal-data columns never are (column mapping). */
export function mappableColumns(dataset: Dataset | undefined): Dataset["schema"]["columns"] {
  return dataset ? dataset.schema.columns.filter((c) => !c.pii) : [];
}

/** Values that found no reference record at all (UnmatchedList), closest first. Rejected ones are decisions. */
export function unmatchedOf(matches: DatasetMatch[]): DatasetMatch[] {
  return matches.filter((m) => m.status === "unmatched").sort((a, b) => b.confidence - a.confidence);
}
