/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/drawer.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.5 Agent activity drawer (live SSE) (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: In progress — 1.1.4 event stub tests done (Day 1); drawer UI tests with 1.3.5
 *
 * Purpose: Frontend test placeholder: AgentActivityDrawer with mocked EventSource.
 *
 * Responsibilities:
 *   - AgentActivityDrawer with mocked EventSource.
 *
 * Implementation Steps:
 *   1. Write Vitest + Testing Library tests against the mock service.
 *   2. Render in both locales (dir ltr/rtl).
 *   3. Run in CI with tsc and lint.
 *
 * Required Technologies:
 *   - Vitest
 *   - Testing Library
 *
 * Expected Interfaces:
 *   - describe/it test suites (no production exports).
 *
 * Dependencies:
 *   - [WBS 1.3.5 depends on] 1.2.4
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Avoid real network calls; use the mock service.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.5] Events from all modules appear live; approval request opens the right page.
 *
 * Testing Instructions:
 *   - [WBS 1.3.5] Test with mocked EventSource.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { useState } from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { AppShell } from "@/components/layout/AppShell";
import { AgentActivityDrawer } from "@/components/shared/AgentActivityDrawer";
import { AgentEventItem } from "@/components/shared/AgentEventItem";
import type { AgentEvent } from "@/contracts/agents";
import { clearAgentEvents, emitAgentEvent, getAgentEvents, subscribeAgentEvents } from "@/lib/agent-events";
import { type ActivityScope, activityScopeFromPath } from "@/lib/routes";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";
import { installFakeApi, setDataSources } from "./fake-api";

// Day 1 (1.1.4): the event stub. Drawer UI tests (1.3.5) follow below.
describe("emitAgentEvent stub", () => {
  afterEach(() => clearAgentEvents());

  it("accepts an AgentEvent without id/at and stores it newest first with both filled in", () => {
    emitAgentEvent({ agent: "profiling", scope: { projectId: "p1" }, action: "Profiling", status: "running", simulated: true });
    emitAgentEvent({ agent: "cleaning", scope: { projectId: "p1" }, action: "Cleaning", status: "queued", simulated: true });

    const [latest, first] = getAgentEvents();
    expect(latest.agent).toBe("cleaning");
    expect(first.agent).toBe("profiling");
    expect(latest.id).not.toBe(first.id);
    expect(Number.isNaN(Date.parse(latest.at))).toBe(false);
  });

  it("notifies subscribers until they unsubscribe", () => {
    const listener = vi.fn();
    const unsubscribe = subscribeAgentEvents(listener);
    emitAgentEvent({ agent: "automation", scope: { workflowId: "w1" }, action: "Run", status: "succeeded", simulated: false });
    unsubscribe();
    emitAgentEvent({ agent: "automation", scope: { workflowId: "w1" }, action: "Run", status: "failed", simulated: false });

    expect(listener).toHaveBeenCalledOnce();
    expect(listener.mock.calls[0][0][0].status).toBe("succeeded");
  });
});

// ── 1.3.5 Agent activity drawer (mocked EventSource) ─────────────────────────

const nav = vi.hoisted(() => ({ pathname: "/dashboard" }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: vi.fn(), push: vi.fn() }),
  usePathname: () => nav.pathname,
}));

class MockEventSource {
  static CONNECTING = 0;
  static OPEN = 1;
  static CLOSED = 2;
  static instances: MockEventSource[] = [];
  readyState = MockEventSource.CONNECTING;
  onopen?: () => void;
  onmessage?: (m: { data: string; lastEventId: string }) => void;
  onerror?: () => void;
  closed = false;
  constructor(public url: string) {
    MockEventSource.instances.push(this);
  }
  close() {
    this.closed = true;
    this.readyState = MockEventSource.CLOSED;
  }
  open() {
    this.readyState = MockEventSource.OPEN;
    this.onopen?.();
  }
  send(e: AgentEvent) {
    this.onmessage?.({ data: JSON.stringify(e), lastEventId: e.id });
  }
}
const lastStream = () => MockEventSource.instances.at(-1)!;

let seq = 0;
const ev = (over: Partial<AgentEvent> = {}): AgentEvent => ({
  id: `e${++seq}`,
  agent: "profiling",
  scope: { projectId: "p1" },
  action: "Profiled visits.csv",
  status: "succeeded",
  at: new Date().toISOString(),
  simulated: false,
  ...over,
});

function renderIn(locale: "en" | "ar", ui: React.ReactNode) {
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: locale === "ar" ? ar : en }} timeZone="UTC">
      {ui}
    </NextIntlClientProvider>,
  );
}

function Harness({ scope, initiallyOpen = true }: { scope?: ActivityScope; initiallyOpen?: boolean }) {
  const [open, setOpen] = useState(initiallyOpen);
  return (
    <>
      <button type="button" onClick={() => setOpen(true)}>
        open drawer
      </button>
      <AgentActivityDrawer open={open} onOpenChange={setOpen} scope={scope} />
    </>
  );
}

/** Opens the drawer on the API with stored history, and returns the live stream once connected. */
async function openOnApi(history: AgentEvent[] = [], scope: ActivityScope = { projectId: "p1" }, locale: "en" | "ar" = "en") {
  const api = installFakeApi({ events: history });
  renderIn(locale, <Harness scope={scope} />);
  await waitFor(() => expect(MockEventSource.instances).toHaveLength(1));
  act(() => lastStream().open());
  return { api, stream: lastStream() };
}

describe("activityScopeFromPath", () => {
  it.each([
    ["/projects/p1/cleaning", { projectId: "p1" }],
    ["/automations/wf%201/analysis", { workflowId: "wf 1" }],
    ["/projects/new", {}],
    ["/projects", {}],
    ["/dashboard", {}],
    [null, {}],
  ] as const)("%s → %o", (path, scope) => {
    expect(activityScopeFromPath(path)).toEqual(scope);
  });
});

describe("AgentActivityDrawer on the API", () => {
  beforeEach(() => {
    setDataSources({ platform: "api" });
    vi.stubGlobal("EventSource", MockEventSource);
    MockEventSource.instances = [];
  });
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
  });

  it("loads the project's history, then shows live events as they arrive", async () => {
    const { api, stream } = await openOnApi([ev({ action: "Uploaded 2 files", agent: "discovery" })]);
    const dialog = screen.getByRole("dialog", { name: "Agent activity" });
    expect(within(dialog).getByText("What the agents did in this project.")).toBeInTheDocument();
    expect(await within(dialog).findByText("Uploaded 2 files")).toBeInTheDocument();
    expect(api.find("GET", "/api/events")[0].query.get("projectId")).toBe("p1");
    expect(stream.url).toContain("/api/events/stream?projectId=p1");
    expect(within(dialog).getByText("Live")).toBeInTheDocument();

    act(() => stream.send(ev({ action: "Cleaning 3 columns", agent: "cleaning", status: "running", progress: 40 })));
    const list = within(dialog).getByRole("list", { name: "Agent activity" });
    expect(list).toHaveAttribute("aria-live", "polite");
    const items = within(list).getAllByRole("listitem");
    expect(items[0]).toHaveTextContent("Cleaning 3 columns"); // newest first
    expect(within(items[0]).getByRole("progressbar")).toHaveAttribute("aria-valuenow", "40");
    expect(within(items[0]).getByText("Cleaning agent")).toBeInTheDocument();
  });

  it("shows events from every module (project and workflow agents) in the global scope", async () => {
    const { stream } = await openOnApi([], {});
    expect(stream.url).not.toContain("projectId");
    act(() => {
      stream.send(ev({ agent: "feasibility", action: "Trained 3 models", scope: { projectId: "p2" } }));
      stream.send(ev({ agent: "automation", action: "Sandbox run finished", scope: { workflowId: "w1" } }));
    });
    expect(screen.getByText("Trained 3 models")).toBeInTheDocument();
    expect(screen.getByText("Sandbox run finished")).toBeInTheDocument();
    expect(screen.getByText("What the agents did across all projects and workflows.")).toBeInTheDocument();
  });

  it("filters by agent", async () => {
    const user = userEvent.setup();
    const { stream } = await openOnApi();
    act(() => {
      stream.send(ev({ agent: "cleaning", action: "Removed duplicates" }));
      stream.send(ev({ agent: "matching", action: "Matched hospitals" }));
    });
    await user.selectOptions(screen.getByLabelText("Agent"), "matching");
    expect(screen.getByText("Matched hospitals")).toBeInTheDocument();
    expect(screen.queryByText("Removed duplicates")).not.toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Agent"), "reporting");
    expect(screen.getByText("This agent has no activity here yet.")).toBeInTheDocument();
  });

  it("an approval request opens the page that owns it and closes the drawer", async () => {
    const user = userEvent.setup();
    const { stream } = await openOnApi();
    act(() =>
      stream.send(
        ev({ agent: "matching", action: "Hospital match needs your decision", status: "awaiting_approval", approvalRequestId: "apr_1" }),
      ),
    );
    const link = screen.getByRole("link", { name: "Open the approval" });
    expect(link).toHaveAttribute("href", "/projects/p1/integration");
    await user.click(link);
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
  });

  it("workflow approvals go to the Watch Me Work page that owns them", async () => {
    const { stream } = await openOnApi([], { workflowId: "w9" });
    act(() =>
      stream.send(ev({ agent: "automation", scope: { workflowId: "w9" }, action: "Approve sandbox run", status: "awaiting_approval" })),
    );
    expect(screen.getByRole("link", { name: "Open the approval" })).toHaveAttribute("href", "/automations/w9/test");
  });

  it("failed events are red with their message; artifacts link out; warnings are flagged", async () => {
    const { stream } = await openOnApi();
    act(() => {
      stream.send(ev({ agent: "cleaning", status: "failed", action: "Cleaning script", message: "Sheet 2 has no header row" }));
      stream.send(ev({ status: "warning", action: "Profiled", message: "214 duplicate visits" }));
      stream.send(ev({ action: "Quality report ready", artifact: { label: "Quality report", href: "/projects/p1/quality" } }));
    });
    const failed = screen.getByText("Sheet 2 has no header row");
    expect(failed).toHaveClass("text-error");
    expect(screen.getByRole("article", { name: "Cleaning agent: Cleaning script" })).toHaveClass("border-error");
    expect(screen.getByText("214 duplicate visits")).toHaveClass("text-warning");
    expect(screen.getByRole("link", { name: "Quality report" })).toHaveAttribute("href", "/projects/p1/quality");
  });

  it("history failure shows an error but the live stream keeps running", async () => {
    installFakeApi({ intercept: () => new Response("down", { status: 503 }) });
    renderIn("en", <Harness scope={{ projectId: "p1" }} />);
    expect(await screen.findByRole("alert")).toBeInTheDocument();
    await waitFor(() => expect(MockEventSource.instances).toHaveLength(1));
    act(() => {
      lastStream().open();
      lastStream().send(ev({ action: "Still live" }));
    });
    expect(screen.getByText("Still live")).toBeInTheDocument();
  });

  it("opens the stream only while open, and closes it with the drawer", async () => {
    const user = userEvent.setup();
    installFakeApi();
    renderIn("en", <Harness initiallyOpen={false} />);
    expect(MockEventSource.instances).toHaveLength(0);

    await user.click(screen.getByRole("button", { name: "open drawer" }));
    await waitFor(() => expect(MockEventSource.instances).toHaveLength(1));
    await user.click(screen.getByRole("button", { name: "Close agent activity" }));
    await waitFor(() => expect(lastStream().closed).toBe(true));
  });

  it("opens from the left in Arabic (inline end) with translated text", async () => {
    await openOnApi([ev({ agent: "discovery", action: "Asked about order history" })], { projectId: "p1" }, "ar");
    const dialog = screen.getByRole("dialog", { name: ar.activity.title });
    expect(document.documentElement.dir).toBe("rtl");
    expect(dialog.className).toContain("end-0");
    expect(dialog.className).toContain("rtl:slide-in-from-left");
    const list = within(dialog).getByRole("list", { name: ar.activity.title });
    expect(await within(list).findByText(ar.agents.discovery)).toBeInTheDocument();
    expect(within(dialog).getByText(ar.activity.scope.project)).toBeInTheDocument();
  });
});

describe("AgentActivityDrawer in MOCK mode", () => {
  beforeEach(() => setDataSources({ platform: "mock" }));
  afterEach(() => {
    vi.unstubAllEnvs();
    clearAgentEvents();
  });

  it("shows simulated events from the in-memory bus, scoped to the project", async () => {
    renderIn("en", <Harness scope={{ projectId: "p1" }} />);
    expect(screen.getByText("No agent activity yet.")).toBeInTheDocument();
    act(() => {
      emitAgentEvent({ agent: "cleaning", scope: { projectId: "p1" }, action: "Mock cleaning", status: "running", simulated: true });
      emitAgentEvent({ agent: "cleaning", scope: { projectId: "p2" }, action: "Other project", status: "running", simulated: true });
    });
    expect(screen.getByText("Mock cleaning")).toBeInTheDocument();
    expect(screen.queryByText("Other project")).not.toBeInTheDocument();
    expect(screen.getByText("Simulated")).toBeInTheDocument();
  });
});

describe("AgentEventItem", () => {
  it.each(["queued", "running", "succeeded", "warning", "failed", "awaiting_approval"] as const)(
    "renders %s in EN and AR",
    (status) => {
      for (const locale of ["en", "ar"] as const) {
        const view = renderIn(locale, <AgentEventItem event={ev({ status, action: `Act ${status}` })} />);
        const msgs = locale === "ar" ? ar : en;
        expect(screen.getByText(msgs.eventStatus[status])).toBeInTheDocument();
        expect(screen.getByText(`Act ${status}`)).toBeInTheDocument();
        view.unmount();
      }
    },
  );

  it("never renders fields other than the action and message (no model reasoning)", () => {
    const leaky = { ...ev({ action: "Mapped columns" }), reasoning: "secret chain of thought" } as AgentEvent;
    renderIn("en", <AgentEventItem event={leaky} />);
    expect(screen.queryByText(/secret chain of thought/)).not.toBeInTheDocument();
  });
});

describe("AppShell activity button", () => {
  beforeEach(() => {
    setDataSources({ platform: "api" });
    vi.stubGlobal("EventSource", MockEventSource);
    MockEventSource.instances = [];
    installFakeApi();
  });
  afterEach(() => {
    vi.unstubAllEnvs();
    vi.unstubAllGlobals();
    nav.pathname = "/dashboard";
  });

  it("opens the drawer scoped to the project in the URL", async () => {
    nav.pathname = "/projects/prj_42/cleaning";
    const user = userEvent.setup();
    renderIn("en", (
      <AppShell title="Cleaning">
        <p>page</p>
      </AppShell>
    ));
    expect(MockEventSource.instances).toHaveLength(0);
    await user.click(screen.getByRole("button", { name: "Agent activity" }));
    expect(await screen.findByRole("dialog", { name: "Agent activity" })).toBeInTheDocument();
    await waitFor(() => expect(MockEventSource.instances).toHaveLength(1));
    expect(lastStream().url).toContain("projectId=prj_42");
  });
});
