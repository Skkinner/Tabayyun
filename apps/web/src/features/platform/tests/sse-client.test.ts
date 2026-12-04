/** WBS 1.3.3: useAgentEvents (SSE client hook) with a mocked EventSource; mock mode uses the in-memory bus. */

import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import type { AgentEvent } from "@/contracts";
import { clearAgentEvents, emitAgentEvent } from "@/lib/agent-events";
import { matchesScope, mergeEvents, parseAgentEvent, reconnectDelay, useAgentEvents } from "@/lib/sse";

const ev = (id: string, scope: AgentEvent["scope"] = { projectId: "p1" }): AgentEvent => ({
  id,
  agent: "profiling",
  scope,
  action: `Step ${id}`,
  status: "running",
  at: "2026-12-04T09:00:00Z",
  simulated: false,
});

class FakeEventSource {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSED = 2;
  static instances: FakeEventSource[] = [];
  readyState = FakeEventSource.CONNECTING;
  onopen?: () => void;
  onmessage?: (m: { data: string; lastEventId: string }) => void;
  onerror?: () => void;
  closed = false;
  constructor(public url: string) {
    FakeEventSource.instances.push(this);
  }
  close() {
    this.closed = true;
    this.readyState = FakeEventSource.CLOSED;
  }
  open() {
    this.readyState = FakeEventSource.OPEN;
    this.onopen?.();
  }
  send(e: AgentEvent | string) {
    const data = typeof e === "string" ? e : JSON.stringify(e);
    this.onmessage?.({ data, lastEventId: typeof e === "string" ? "" : e.id });
  }
}

describe("helpers", () => {
  it("parses valid events and ignores malformed ones", () => {
    expect(parseAgentEvent(JSON.stringify(ev("a")))?.id).toBe("a");
    expect(parseAgentEvent("not json")).toBeNull();
    expect(parseAgentEvent(JSON.stringify({ id: "x", agent: "a", action: "b", status: "weird", at: "t" }))).toBeNull();
  });

  it("matches scope; no scope means everything", () => {
    expect(matchesScope(ev("a"), {})).toBe(true);
    expect(matchesScope(ev("a"), { projectId: "p2" })).toBe(false);
    expect(matchesScope(ev("a", { workflowId: "w1" }), { workflowId: "w1" })).toBe(true);
  });

  it("merges newest first without duplicates and caps the list", () => {
    const merged = mergeEvents([ev("b"), ev("a")], [ev("b"), ev("c"), ev("d")], 3);
    expect(merged.map((e) => e.id)).toEqual(["d", "c", "b"]);
  });

  it("backs off exponentially up to 30 s", () => {
    expect([0, 1, 2, 10].map(reconnectDelay)).toEqual([1000, 2000, 4000, 30000]);
  });
});

describe("useAgentEvents (api mode)", () => {
  beforeEach(() => {
    FakeEventSource.instances = [];
    vi.stubGlobal("EventSource", FakeEventSource);
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://api.test");
  });
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
    vi.useRealTimers();
  });

  const history = (events: AgentEvent[]) =>
    vi.fn().mockResolvedValue(new Response(JSON.stringify({ ok: true, data: events, origin: "computed", requestId: "r" })));

  it("loads history, then streams from the newest stored event", async () => {
    const fetchMock = history([ev("h1"), ev("h2")]);
    vi.stubGlobal("fetch", fetchMock);
    const { result } = renderHook(() => useAgentEvents({ projectId: "p1" }, { source: "api" }));
    expect(result.current.status).toBe("connecting");

    await waitFor(() => expect(FakeEventSource.instances).toHaveLength(1));
    expect(String(fetchMock.mock.calls[0][0])).toBe("http://api.test/api/events?projectId=p1&limit=50");
    expect(FakeEventSource.instances[0].url).toBe("http://api.test/api/events/stream?projectId=p1&lastEventId=h2");

    const es = FakeEventSource.instances[0];
    act(() => es.open());
    expect(result.current.status).toBe("open");
    act(() => {
      es.send(ev("e3"));
      es.send(ev("h2")); // replayed duplicate
      es.send("{broken");
      es.send(ev("other", { projectId: "p9" }));
    });
    expect(result.current.events.map((e) => e.id)).toEqual(["e3", "h2", "h1"]);
  });

  it("reopens the stream with backoff when the browser gives up", async () => {
    vi.stubGlobal("fetch", history([]));
    renderHook(() => useAgentEvents({ workflowId: "w1" }, { source: "api" }));
    await waitFor(() => expect(FakeEventSource.instances).toHaveLength(1));
    vi.useFakeTimers();
    const first = FakeEventSource.instances[0];
    act(() => {
      first.open();
      first.send(ev("e1", { workflowId: "w1" }));
      first.readyState = FakeEventSource.CLOSED;
      first.onerror?.();
    });
    expect(first.closed).toBe(true);
    act(() => vi.advanceTimersByTime(1000));
    expect(FakeEventSource.instances).toHaveLength(2);
    expect(FakeEventSource.instances[1].url).toContain("lastEventId=e1");
  });

  it("closes the stream on unmount and when the scope changes", async () => {
    vi.stubGlobal("fetch", history([]));
    const { rerender, unmount } = renderHook(({ id }) => useAgentEvents({ projectId: id }, { source: "api" }), {
      initialProps: { id: "p1" },
    });
    await waitFor(() => expect(FakeEventSource.instances).toHaveLength(1));
    rerender({ id: "p2" });
    await waitFor(() => expect(FakeEventSource.instances).toHaveLength(2));
    expect(FakeEventSource.instances[0].closed).toBe(true);
    expect(FakeEventSource.instances[1].url).toContain("projectId=p2");
    unmount();
    expect(FakeEventSource.instances[1].closed).toBe(true);
  });

  it("keeps streaming when history fails, and exposes the error for ErrorState", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("offline")));
    const { result } = renderHook(() => useAgentEvents({}, { source: "api" }));
    await waitFor(() => expect(FakeEventSource.instances).toHaveLength(1));
    expect(result.current.error?.error.code).toBe("UNKNOWN");
  });
});

describe("useAgentEvents (mock mode)", () => {
  afterEach(() => clearAgentEvents());

  it("follows the in-memory bus for the scope", () => {
    const { result } = renderHook(() => useAgentEvents({ projectId: "p1" }, { source: "mock" }));
    expect(result.current.status).toBe("open");
    act(() => {
      emitAgentEvent({ agent: "profiling", scope: { projectId: "p1" }, action: "Profile", status: "running", simulated: true });
      emitAgentEvent({ agent: "profiling", scope: { projectId: "p2" }, action: "Other", status: "running", simulated: true });
    });
    expect(result.current.events.map((e) => e.action)).toEqual(["Profile"]);
    expect(result.current.events[0].simulated).toBe(true);
  });
});
