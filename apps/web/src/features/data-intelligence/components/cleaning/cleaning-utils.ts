// Pure helpers for the cleaning studio (WBS 3.4.2 · Member 3). No React here, so they are unit-tested.
import type { CellChange, CleaningOperation, CleaningResult } from "@/contracts/data";

export type Decision = CleaningOperation["decision"];
export type DiffView = "original" | "cleaned" | "side";
export type HistoryItem = CleaningResult["history"][number];

/** Operations the engine is sure about and that still wait for a decision. */
export function pendingDeterministic(ops: CleaningOperation[]): CleaningOperation[] {
  return ops.filter((o) => o.kind === "deterministic" && o.decision === "pending");
}

export function countByDecision(ops: CleaningOperation[]): Record<Decision, number> {
  const out: Record<Decision, number> = { pending: 0, approved: 0, rejected: 0 };
  for (const o of ops) out[o.decision] += 1;
  return out;
}

/** Ambiguous first (they need a person), then the order of the engine. */
export function orderOperations(ops: CleaningOperation[]): CleaningOperation[] {
  return ops
    .map((o, i) => ({ o, i }))
    .sort((a, b) => Number(b.o.kind === "ambiguous" && b.o.decision === "pending") - Number(a.o.kind === "ambiguous" && a.o.decision === "pending") || a.i - b.i)
    .map(({ o }) => o);
}

/**
 * Changes to show. "original" and "side" show every proposed change (so the user can judge them);
 * "cleaned" shows only approved operations: rejected or pending ones never appear in the cleaned view.
 */
export function visibleChanges(result: Pick<CleaningResult, "changes" | "operations">, view: DiffView, operationId?: string): CellChange[] {
  const approved = new Set(result.operations.filter((o) => o.decision === "approved").map((o) => o.id));
  return result.changes.filter(
    (c) => (view !== "cleaned" || approved.has(c.operationId)) && (!operationId || c.operationId === operationId),
  );
}

/**
 * The engine's script with the decisions applied: blocks of operations that are not approved
 * become one comment line "[skipped: …]". The API already sends it this way; the mock uses this.
 */
export function scriptWithDecisions(script: string, ops: Pick<CleaningOperation, "id" | "decision">[]): string {
  const decision = new Map(ops.map((o) => [o.id, o.decision]));
  const out: string[] = [];
  let skipping = false;
  for (const line of script.split("\n")) {
    const head = /^# (op_\d+) · /.exec(line);
    if (head) {
      const d = decision.get(head[1]) ?? "pending";
      const title = line.replace(/ {2}\[skipped: \w+\]$/, "");
      skipping = d !== "approved";
      out.push(skipping ? `${title}  [skipped: ${d}]` : title);
      continue;
    }
    if (skipping && line.trim() !== "") continue;
    if (line.trim() === "") skipping = false;
    out.push(line);
  }
  return out.join("\n");
}

/** Whether "Undo" applies: the operation has a decision and its last history entry is that decision. */
export function canUndo(op: Pick<CleaningOperation, "id" | "decision">, history: HistoryItem[]): boolean {
  if (op.decision === "pending") return false;
  const last = [...history].reverse().find((h) => h.operationId === op.id);
  return !last || last.decision === op.decision;
}

/** Quality after, scaled by how many changed cells are approved (mock only; the API computes it). */
export function scaledQuality(before: number, afterAll: number, ops: CleaningOperation[]): number {
  const total = ops.reduce((s, o) => s + o.affectedCells, 0);
  const approved = ops.filter((o) => o.decision === "approved").reduce((s, o) => s + o.affectedCells, 0);
  if (total === 0) return before;
  return Math.round((before + (afterAll - before) * (approved / total)) * 10) / 10;
}

export function downloadText(text: string, fileName: string, type = "text/x-python"): void {
  if (typeof document === "undefined") return;
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = fileName;
  a.click();
  URL.revokeObjectURL(url);
}

/**
 * What an ambiguous operation asks, as message parameters, so the question is shown in the page's
 * language (review fix: the API's question text is English). Built from the operation's own
 * changes: the columns, up to 4 "before → after" pairs, and how many cells it touches.
 * null when the rule has no question of its own (the API text is shown then).
 */
export function questionParams(
  op: CleaningOperation,
  changes: CleaningResult["changes"],
): { key: "zero" | "match"; columns: string; sample: string; count: number } | null {
  const mine = changes.filter((c) => c.operationId === op.id);
  const columns = [...new Set(mine.map((c) => c.column))].join(", ");
  const pairs = [...new Set(mine.map((c) => `${c.before ?? ""} → ${c.after ?? ""}`))];
  const sample = pairs.slice(0, 4).join(" · ") + (pairs.length > 4 ? " …" : "");
  if (op.rule === "text_to_null") return { key: "zero", columns, sample, count: op.affectedCells };
  if (op.rule === "map_region" || op.rule === "map_hospital") return { key: "match", columns, sample, count: op.affectedCells };
  return null;
}
