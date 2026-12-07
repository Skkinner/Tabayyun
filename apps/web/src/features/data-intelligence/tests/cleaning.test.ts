// WBS 3.4.2 · cleaning studio: decisions, cleaned view, script, undo, quality. Mock = real engine output.
import { beforeEach, describe, expect, it } from "vitest";

import type { CleaningResult } from "@/contracts/data";

import {
  canUndo,
  countByDecision,
  orderOperations,
  pendingDeterministic,
  questionParams,
  scaledQuality,
  scriptWithDecisions,
  visibleChanges,
} from "../components/cleaning/cleaning-utils";
import cleaning from "../mocks/cleaning.demo_a.json";
import { dataMock, resetMockCleaning } from "../services/data.mock";

const fixture = cleaning as unknown as CleaningResult;
const ID = "ds_er_visits";

beforeEach(() => resetMockCleaning());

async function load(): Promise<CleaningResult> {
  const res = await dataMock.getCleaning(ID);
  if (!res.ok) throw new Error(res.error.code);
  return res.data;
}

async function decide(...pairs: [string, "approved" | "rejected" | "pending"][]): Promise<CleaningResult> {
  const res = await dataMock.decide(ID, pairs.map(([operationId, decision]) => ({ operationId, decision })));
  if (!res.ok) throw new Error(res.error.code);
  return res.data;
}

describe("the plan", () => {
  it("starts with every operation waiting, ambiguous ones first", async () => {
    const r = await load();
    expect(countByDecision(r.operations)).toEqual({ pending: 10, approved: 0, rejected: 0 });
    const ordered = orderOperations(r.operations);
    expect(ordered.slice(0, 2).every((o) => o.kind === "ambiguous")).toBe(true);
    expect(ordered.filter((o) => o.kind === "ambiguous").every((o) => o.question)).toBe(true);
  });

  it("bulk approve takes the sure fixes only", async () => {
    const r = await load();
    const bulk = pendingDeterministic(r.operations);
    expect(bulk).toHaveLength(8);
    const after = await decide(...bulk.map((o) => [o.id, "approved"] as [string, "approved"]));
    expect(countByDecision(after.operations)).toEqual({ pending: 2, approved: 8, rejected: 0 });
  });
});

describe("rejected operations never reach the cleaned view or the script", () => {
  it("cleaned view shows approved operations only", async () => {
    const r = await decide(["op_01", "approved"], ["op_10", "rejected"]);
    const cleaned = visibleChanges(r, "cleaned");
    expect(cleaned.length).toBeGreaterThan(0);
    expect(cleaned.every((c) => c.operationId === "op_01")).toBe(true);
    expect(visibleChanges(r, "side").some((c) => c.operationId === "op_10")).toBe(true);
  });

  it("the script runs approved operations and comments out the rest", async () => {
    const r = await decide(["op_06", "approved"], ["op_10", "rejected"]);
    expect(r.script).toContain("run('convert_hijri'");
    expect(r.script).not.toContain("run('mask_pii'");
    expect(r.script).toMatch(/# op_10 · mask_pii .*\[skipped: rejected\]/);
    expect(r.script).toMatch(/# op_01 · .*\[skipped: pending\]/);
  });

  it("an ambiguous block disappears when it is not approved", () => {
    const ops = fixture.operations.map((o) => ({ id: o.id, decision: o.id === "op_09" ? "rejected" : "approved" }) as const);
    const script = scriptWithDecisions(fixture.script, ops);
    expect(script).not.toContain("edit('map_hospital'");
    expect(script).toContain("edit('text_to_null'");
    expect(scriptWithDecisions(fixture.script, fixture.operations.map((o) => ({ id: o.id, decision: "approved" as const })))).toBe(fixture.script);
  });

  it("selecting an operation filters the changes", async () => {
    const r = await load();
    expect(visibleChanges(r, "original", "op_06").every((c) => c.operationId === "op_06")).toBe(true);
  });
});

describe("history and undo", () => {
  it("undo puts the operation back and logs it", async () => {
    await decide(["op_02", "approved"]);
    const r = await decide(["op_02", "pending"]);
    expect(r.operations.find((o) => o.id === "op_02")?.decision).toBe("pending");
    expect(r.history.map((h) => h.decision)).toEqual(["approved", "undone"]);
  });

  it("canUndo only after a decision", async () => {
    const r = await decide(["op_03", "rejected"]);
    const op = (id: string) => r.operations.find((o) => o.id === id)!;
    expect(canUndo(op("op_03"), r.history)).toBe(true);
    expect(canUndo(op("op_04"), r.history)).toBe(false);
  });

  it("an unknown operation is refused and changes nothing", async () => {
    const res = await dataMock.decide(ID, [{ operationId: "op_99", decision: "approved" }]);
    expect(res.ok).toBe(false);
    expect(countByDecision((await load()).operations).pending).toBe(10);
  });
});

describe("quality before and after", () => {
  it("goes from 91.0 to the full score as operations are approved", async () => {
    expect((await load()).qualityAfter).toBe(91);
    const all = await decide(...fixture.operations.map((o) => [o.id, "approved"] as [string, "approved"]));
    expect(all.qualityAfter).toBe(fixture.qualityAfter);
    expect(scaledQuality(90, 100, [])).toBe(90);
  });

  it("personal data is never in the changes", () => {
    const pii = fixture.operations.find((o) => o.rule === "mask_pii")!;
    const masked = fixture.changes.filter((c) => c.operationId === pii.id);
    expect(masked.length).toBeGreaterThan(0);
    expect(masked.every((c) => c.before === "•••")).toBe(true);
  });
});

describe("questions in the page's language (review fix)", () => {
  const result = cleaning as unknown as CleaningResult;
  const op = (id: string) => result.operations.find((o) => o.id === id)!;

  it("asks about zeros with the columns, not the API's English text", () => {
    const q = questionParams(op("op_04"), result.changes);
    expect(q?.key).toBe("zero");
    expect(q?.columns.length).toBeGreaterThan(0);
  });

  it("asks about uncertain matches with a sample and the count", () => {
    const q = questionParams(op("op_09"), result.changes);
    expect(q?.key).toBe("match");
    expect(q?.sample).toContain("→");
    expect(q?.count).toBe(op("op_09").affectedCells);
  });

  it("has no question of its own for other rules", () => {
    expect(questionParams(op("op_05"), result.changes)).toBeNull();
  });
});
