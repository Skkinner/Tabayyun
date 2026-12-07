// PR #3 review fix: a slower answer for an earlier pair of files must not replace the current one.
import { act, renderHook, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

const pending = vi.hoisted(() => new Map<string, (value: unknown) => void>());

vi.mock("../services/data.service", () => ({
  getDataService: () => ({
    integrate: (_projectId: string, left: string, right: string) =>
      new Promise((resolve) => pending.set(`${left}|${right}`, resolve)),
  }),
}));

import { useIntegration } from "../hooks/useIntegration";

const answer = (right: string) => ({
  ok: true,
  data: { leftDatasetId: "a", rightDatasetId: right, matches: [], skipped: false },
});

describe("useIntegration", () => {
  it("drops a stale answer for the previous pair", async () => {
    const { result, rerender } = renderHook(({ right }) => useIntegration("p1", "a", right), {
      initialProps: { right: "b" },
    });
    await waitFor(() => expect(pending.has("a|b")).toBe(true));
    rerender({ right: "c" });
    await waitFor(() => expect(pending.has("a|c")).toBe(true));

    await act(async () => pending.get("a|c")!(answer("c")));
    await act(async () => pending.get("a|b")!(answer("b"))); // the old pair answers last

    expect(result.current.state.status).toBe("ready");
    if (result.current.state.status === "ready") expect(result.current.state.result.rightDatasetId).toBe("c");
  });
});
