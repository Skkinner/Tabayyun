/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/dashboard.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: Frontend test placeholder: Empty and seeded states; Continue opens currentStage.
 *
 * Responsibilities:
 *   - Empty and seeded states; Continue opens currentStage.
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
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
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
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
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
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import DashboardPage from "@/app/dashboard/page";
import type { HumanApprovalRequest } from "@/contracts/agents";
import type { Project } from "@/contracts/project";
import { approvalRoute, continueRoute, stageProgress, stageRoute } from "@/features/platform";
import { resetMockProjectRepository } from "@/lib/project-repository";
import projectsSeed from "@/lib/fixtures/projects.seed.json";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";
import { SilentEventSource, installFakeApi, setDataSources } from "./fake-api";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: vi.fn(), push: vi.fn() }),
  usePathname: () => "/dashboard",
}));

const seed = projectsSeed as Project[];

function renderIn(locale: "en" | "ar", ui: React.ReactNode) {
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: locale === "ar" ? ar : en }} timeZone="UTC">
      {ui}
    </NextIntlClientProvider>,
  );
}

/** The MetricCard whose label is `label` (label and value share one <dl>). */
function metric(label: string) {
  const dt = screen.getByText(label, { selector: "dt" });
  return dt.closest("dl") as HTMLElement;
}

beforeEach(() => {
  resetMockProjectRepository();
  vi.stubGlobal("EventSource", SilentEventSource);
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

// ── Navigation helpers ────────────────────────────────────────────────────────

describe("navigation", () => {
  it("Continue resumes the project's currentStage", () => {
    expect(continueRoute({ id: "prj_demo_a", currentStage: "cleaning" })).toBe("/projects/prj_demo_a/cleaning");
    expect(stageRoute("a b", "report")).toBe("/projects/a%20b/report");
  });

  it.each([
    ["discovery", { projectId: "p" }, "/projects/p/problem"],
    ["cleaning", { projectId: "p" }, "/projects/p/cleaning"],
    ["matching", { projectId: "p" }, "/projects/p/integration"],
    ["reporting", { projectId: "p" }, "/projects/p/report"],
    ["workflow_analysis", { workflowId: "w" }, "/automations/w/analysis"],
    ["automation", { workflowId: "w" }, "/automations/w/test"],
    ["profiling", {}, "/dashboard"],
  ] as const)("approval from %s opens the page that owns it", (agent, scope, href) => {
    expect(approvalRoute({ agent, scope } as Pick<HumanApprovalRequest, "agent" | "scope">)).toBe(href);
  });

  it("counts done and skipped stages as progress", () => {
    const demoC = seed.find((p) => p.demo === "C")!;
    expect(stageProgress(demoC)).toEqual({ current: 7, total: 8 });
  });
});

// ── MOCK mode (seeded) ────────────────────────────────────────────────────────

describe("dashboard in MOCK mode", () => {
  beforeEach(() => setDataSources({ platform: "mock" }));

  it("shows the seeded overview with Simulated badges", async () => {
    renderIn("en", <DashboardPage />);
    expect(screen.getByRole("heading", { level: 1, name: "Dashboard" })).toBeInTheDocument();

    await waitFor(() => expect(within(metric("Active projects")).getByText("4")).toBeInTheDocument());
    await waitFor(() => expect(within(metric("Pending reviews")).getByText("2")).toBeInTheDocument());
    expect(within(metric("Workflows")).getByText("2")).toBeInTheDocument();
    expect(within(metric("Hours saved / month (est.)")).getByText("46")).toBeInTheDocument();
    expect(screen.getAllByText("Simulated").length).toBeGreaterThan(0);
  });

  it("Continue opens each active project's current stage; completed are on their own tab", async () => {
    const user = userEvent.setup();
    renderIn("en", <DashboardPage />);
    const link = await screen.findByRole("link", { name: "Continue Hajj emergency department planning" });
    expect(link).toHaveAttribute("href", "/projects/prj_demo_a/cleaning");
    expect(screen.queryByText("Retail shrinkage analysis")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Completed" }));
    expect(screen.getByRole("button", { name: "Completed" })).toHaveAttribute("aria-pressed", "true");
    expect(screen.getByText("Retail shrinkage analysis")).toBeInTheDocument();
    expect(screen.queryByText("Hajj emergency department planning")).not.toBeInTheDocument();
  });

  it("pending reviews link to the page that owns the approval", async () => {
    renderIn("en", <DashboardPage />);
    const review = await screen.findByRole("link", { name: "Review: Confirm hospital match" });
    expect(review).toHaveAttribute("href", "/projects/prj_demo_a/integration");
  });

  it("lists the 12 seeded agent events, newest first", async () => {
    renderIn("en", <DashboardPage />);
    const section = (await screen.findByRole("heading", { name: "Recent activity" })).closest("section")!;
    const items = within(section).getAllByRole("listitem");
    expect(items).toHaveLength(12);
    expect(items[0]).toHaveTextContent("Normalised Hijri dates in visit_date");
    expect(within(items[0]).getByText("Cleaning agent")).toBeInTheDocument();
  });

  it("renders fully in Arabic with dir=rtl and Western digits", async () => {
    renderIn("ar", <DashboardPage />);
    expect(document.documentElement.dir).toBe("rtl");
    expect(screen.getByRole("heading", { level: 1, name: ar.nav.dashboard })).toBeInTheDocument();
    await waitFor(() => expect(within(metric(ar.dashboard.metrics.activeProjects)).getByText("4")).toBeInTheDocument());
    expect(screen.getByRole("heading", { name: ar.dashboard.activity.title })).toBeInTheDocument();
    expect(screen.queryByText(/[٠-٩]/)).not.toBeInTheDocument();
  });
});

// ── API mode (fake HTTP backend) ──────────────────────────────────────────────

describe("dashboard layout keeps reading order", () => {
  beforeEach(() => setDataSources({ platform: "mock" }));

  it("renders Projects, Recent activity, Pending reviews, Workflows in that DOM order", async () => {
    renderIn("en", <DashboardPage />);
    await screen.findByRole("link", { name: "Continue Hajj emergency department planning" });
    const ids = Array.from(document.querySelectorAll('h2[id^="dash-"]')).map((h) => h.id);
    expect(ids).toEqual(["dash-projects", "dash-activity", "dash-reviews", "dash-workflows"]);
  });
});

describe("dashboard on the API", () => {
  beforeEach(() => setDataSources({ platform: "api" }));

  const approval: HumanApprovalRequest = {
    id: "apr_1",
    agent: "cleaning",
    scope: { projectId: "prj_demo_a" },
    title: "Approve 3 cleaning operations",
    question: "Apply them?",
    options: [],
    status: "pending",
  };

  it("reads projects, pending approvals and summaries from the API", async () => {
    const api = installFakeApi({
      projects: seed,
      approvals: [approval, { ...approval, id: "apr_2", status: "approved", title: "Old" }],
      summaries: { wmw: { module: "wmw", active: 3, pendingReviews: 1 } },
    });
    renderIn("en", <DashboardPage />);

    await waitFor(() => expect(within(metric("Active projects")).getByText("4")).toBeInTheDocument());
    await waitFor(() => expect(within(metric("Pending reviews")).getByText("1")).toBeInTheDocument());
    await waitFor(() => expect(within(metric("Workflows")).getByText("3")).toBeInTheDocument());

    // Data from the API carries origin "user": no Simulated badge anywhere.
    expect(screen.queryByText("Simulated")).not.toBeInTheDocument();
    // The dashboard never asks for archived projects and only for pending approvals.
    expect(api.find("GET", "/api/projects")[0].query.get("includeArchived")).toBeNull();
    expect(api.find("GET", "/api/approvals")[0].query.get("status")).toBe("pending");
    expect(await screen.findByRole("link", { name: "Review: Approve 3 cleaning operations" })).toHaveAttribute(
      "href",
      "/projects/prj_demo_a/cleaning",
    );
  });

  it("a module summary that is not live shows '—' while other tiles still render", async () => {
    installFakeApi({ projects: seed, approvals: [] }); // no /summary endpoints → 404
    renderIn("en", <DashboardPage />);

    await waitFor(() => expect(within(metric("Active projects")).getByText("4")).toBeInTheDocument());
    await waitFor(() => expect(within(metric("Workflows")).getByLabelText("Not available")).toBeInTheDocument());
    // No live source for hours saved yet: no invented number.
    expect(within(metric("Hours saved / month (est.)")).getByLabelText("Not available")).toBeInTheDocument();
    expect(screen.getByText("Workflow summary is not available right now.")).toBeInTheDocument();
    expect(screen.getByText("Nothing is waiting for your decision.")).toBeInTheDocument();
  });

  it("first-time user with no projects and no workflows sees the empty state with both CTAs", async () => {
    installFakeApi({ projects: [], summaries: { wmw: { module: "wmw", active: 0, pendingReviews: 0 } } });
    renderIn("en", <DashboardPage />);

    const empty = (await screen.findByRole("heading", { name: "Welcome to Tabayyun" })).parentElement!;
    expect(within(empty).getByRole("link", { name: "New AI project" })).toHaveAttribute("href", "/projects/new");
    expect(within(empty).getByRole("link", { name: "Watch Me Work" })).toHaveAttribute("href", "/automations/new");
  });

  it("a failed projects request shows ErrorState with Retry, and Retry loads the data", async () => {
    let fail = true;
    const api = installFakeApi({
      projects: seed,
      intercept: (call) => {
        if (fail && call.path === "/api/projects") throw new TypeError("Failed to fetch");
        return undefined;
      },
    });
    const user = userEvent.setup();
    renderIn("en", <DashboardPage />);

    const section = (await screen.findByRole("heading", { name: "Projects" })).closest("section")!;
    const alert = await within(section).findByRole("alert");
    expect(alert).toHaveTextContent("Something went wrong. Please try again.");
    expect(alert).not.toHaveTextContent("Failed to fetch"); // never raw error text
    expect(within(metric("Active projects")).getByLabelText("Not available")).toBeInTheDocument();

    fail = false;
    await user.click(within(alert).getByRole("button", { name: "Try again" }));
    expect(await within(section).findByRole("link", { name: "Continue Hajj emergency department planning" })).toBeInTheDocument();
    expect(api.find("GET", "/api/projects")).toHaveLength(2);
  });

  it("loads activity history from /api/events and then opens the live stream", async () => {
    const api = installFakeApi({
      projects: seed,
      events: [
        { id: "e1", agent: "profiling", scope: { projectId: "prj_demo_a" }, action: "Profiled 3 files", status: "succeeded", at: "2026-12-05T10:00:00Z", simulated: false },
      ],
    });
    SilentEventSource.instances = [];
    renderIn("en", <DashboardPage />);

    expect(await screen.findByText("Profiled 3 files")).toBeInTheDocument();
    await act(async () => {});
    expect(api.find("GET", "/api/events")).toHaveLength(1);
    expect(SilentEventSource.instances.at(-1)?.url).toContain("/api/events/stream");
    expect(screen.getByText("Live")).toBeInTheDocument();
  });
});
