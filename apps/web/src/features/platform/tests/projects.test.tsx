/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/projects.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: Frontend test placeholder: Search/filter/rename/archive/delete with confirm.
 *
 * Responsibilities:
 *   - Search/filter/rename/archive/delete with confirm.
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

import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import ProjectsPage from "@/app/projects/page";
import type { Project } from "@/contracts/project";
import { defaultProjectFilters, filterProjects, usePreferencesStore } from "@/features/platform";
import { mockProjectsService } from "@/features/platform/services/projects.service";
import { InMemoryProjectRepository, resetMockProjectRepository } from "@/lib/project-repository";
import projectsSeed from "@/lib/fixtures/projects.seed.json";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";
import { installFakeApi, setDataSources } from "./fake-api";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: vi.fn(), push: vi.fn() }),
  usePathname: () => "/projects",
}));

const seed = projectsSeed as Project[];
const demoA = "Hajj emergency department planning";

function renderIn(locale: "en" | "ar", ui: React.ReactNode) {
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: locale === "ar" ? ar : en }} timeZone="UTC">
      {ui}
    </NextIntlClientProvider>,
  );
}

const table = () => screen.getByRole("table", { name: "Projects" });
const rowNames = () =>
  within(table())
    .getAllByRole("row")
    .slice(1)
    .map((r) => within(r).getAllByRole("cell")[0].textContent);

beforeEach(() => {
  resetMockProjectRepository();
  localStorage.clear();
  usePreferencesStore.getState().reset(); // the table/cards choice is remembered across visits
});
afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

// ── Filters ───────────────────────────────────────────────────────────────────

describe("filterProjects", () => {
  it("hides archived by default and shows them with the toggle", () => {
    expect(filterProjects(seed, defaultProjectFilters)).toHaveLength(5);
    expect(filterProjects(seed, { ...defaultProjectFilters, showArchived: true })).toHaveLength(6);
  });

  it("combines search AND status AND stage", () => {
    const f = { ...defaultProjectFilters, query: "  HAJJ " };
    expect(filterProjects(seed, f).map((p) => p.id)).toEqual(["prj_demo_a"]);
    expect(filterProjects(seed, { ...f, status: "data_preparation" })).toHaveLength(1);
    expect(filterProjects(seed, { ...f, status: "completed" })).toHaveLength(0);
    expect(filterProjects(seed, { ...f, stage: "report" })).toHaveLength(0);
    expect(filterProjects(seed, { ...defaultProjectFilters, stage: "report" }).map((p) => p.id)).toEqual([
      "prj_demo_c",
      "prj_seed_05",
    ]);
  });

  it("searches organization, industry and Arabic text", () => {
    expect(filterProjects(seed, { ...defaultProjectFilters, query: "education" })).toHaveLength(1);
    expect(filterProjects(seed, { ...defaultProjectFilters, query: "قطع الغيار" })[0].id).toBe("prj_seed_03");
  });
});

// ── In-memory repository (MOCK mode and M2/M3) ────────────────────────────────

describe("InMemoryProjectRepository", () => {
  it("creates in interviewing, lists newest first and hides archived by default", async () => {
    const repo = new InMemoryProjectRepository(seed);
    const created = await repo.create({
      name: "New",
      organization: "Org",
      industry: "Health",
      initialProblem: "p",
      desiredOutcome: "o",
    });
    expect(created).toMatchObject({ status: "interviewing", currentStage: "interview" });
    expect(created.stages.interview).toBe("in_progress");
    const list = await repo.list();
    expect(list[0].id).toBe(created.id);
    expect(list.some((p) => p.status === "archived")).toBe(false);
    expect(await repo.list({ includeArchived: true })).toHaveLength(7);
  });

  it("archive remembers the status and restore brings it back; stages merge on update", async () => {
    const repo = new InMemoryProjectRepository(seed);
    await repo.archive("prj_demo_a");
    expect((await repo.get("prj_demo_a"))?.status).toBe("archived");
    expect((await repo.restore("prj_demo_a")).status).toBe("data_preparation");
    const updated = await repo.update("prj_demo_a", { stages: { cleaning: "done" } as Project["stages"], id: "hack" });
    expect(updated.id).toBe("prj_demo_a");
    expect(updated.stages.cleaning).toBe("done");
    expect(updated.stages.interview).toBe("done");
  });

  it("returns copies and reports unknown ids as NOT_FOUND envelopes through the service", async () => {
    const repo = new InMemoryProjectRepository(seed);
    const p = (await repo.get("prj_demo_a"))!;
    p.name = "mutated";
    expect((await repo.get("prj_demo_a"))!.name).toBe(demoA);
    const res = await mockProjectsService(() => repo).rename("nope", "x");
    expect(res.ok).toBe(false);
    if (!res.ok) expect(res.error.code).toBe("NOT_FOUND");
  });
});

// ── Page in MOCK mode ─────────────────────────────────────────────────────────

describe("/projects in MOCK mode", () => {
  beforeEach(() => setDataSources({ platform: "mock" }));

  it("lists the seeded projects with archived hidden, and the toggle shows them", async () => {
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);
    await screen.findByRole("table", { name: "Projects" });
    expect(rowNames()).toHaveLength(5);
    expect(screen.getByText("5 projects")).toBeInTheDocument();
    expect(screen.queryByText("Water meter anomaly detection")).not.toBeInTheDocument();
    expect(screen.getAllByText("Simulated").length).toBeGreaterThan(0);

    await user.click(screen.getByRole("checkbox", { name: "Show archived" }));
    expect(rowNames()).toHaveLength(6);
    expect(screen.getByRole("button", { name: "Restore Water meter anomaly detection" })).toBeInTheDocument();
  });

  it("search, status and stage filters combine; Clear filters resets them", async () => {
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);
    await screen.findByRole("table", { name: "Projects" });

    await user.selectOptions(screen.getByLabelText("Stage"), "report");
    expect(rowNames()).toEqual(["Customer complaint auto-routing", "Retail shrinkage analysis"]);
    await user.selectOptions(screen.getByLabelText("Status"), "completed");
    expect(rowNames()).toEqual(["Retail shrinkage analysis"]);
    await user.type(screen.getByRole("searchbox", { name: "Search projects" }), "hajj");
    expect(screen.getByRole("heading", { name: "No projects match" })).toBeInTheDocument();

    await user.click(screen.getAllByRole("button", { name: "Clear filters" })[0]);
    expect(rowNames()).toHaveLength(5);
  });

  it("Continue opens currentStage in table and card views", async () => {
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);
    const link = await screen.findByRole("link", { name: `Continue ${demoA}` });
    expect(link).toHaveAttribute("href", "/projects/prj_demo_a/cleaning");

    await user.click(screen.getByRole("button", { name: "Cards" }));
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
    const card = screen.getByRole("article", { name: demoA });
    expect(within(card).getByRole("link", { name: `Continue ${demoA}` })).toHaveAttribute(
      "href",
      "/projects/prj_demo_a/cleaning",
    );
    expect(within(card).getByText("Demo A")).toBeInTheDocument();
  });

  it("renders in Arabic with dir=rtl", async () => {
    renderIn("ar", <ProjectsPage />);
    expect(document.documentElement.dir).toBe("rtl");
    expect(screen.getByRole("heading", { level: 1, name: ar.nav.projects })).toBeInTheDocument();
    expect(await screen.findByRole("table", { name: ar.projects.caption })).toBeInTheDocument();
    expect(screen.getByRole("columnheader", { name: new RegExp(ar.projects.columns.organization) })).toBeInTheDocument();
    expect(screen.queryByText(/[٠-٩]/)).not.toBeInTheDocument();
  });
});

// ── Page on the API (fake HTTP backend) ───────────────────────────────────────

describe("/projects on the API", () => {
  beforeEach(() => setDataSources({ platform: "api" }));

  it("loads archived too (for the toggle) but shows them only on request", async () => {
    const api = installFakeApi({ projects: seed });
    renderIn("en", <ProjectsPage />);
    await screen.findByRole("table", { name: "Projects" });
    expect(api.find("GET", "/api/projects")[0].query.get("includeArchived")).toBe("true");
    expect(rowNames()).toHaveLength(5);
    expect(screen.queryByText("Simulated")).not.toBeInTheDocument();
  });

  it("rename sends PATCH {name} and the new name survives a reload", async () => {
    const api = installFakeApi({ projects: seed });
    const user = userEvent.setup();
    const view = renderIn("en", <ProjectsPage />);

    await user.click(await screen.findByRole("button", { name: `Rename ${demoA}` }));
    const dialog = await screen.findByRole("dialog", { name: "Rename project" });
    const input = within(dialog).getByLabelText("Project name");
    await user.clear(input);
    await user.click(within(dialog).getByRole("button", { name: "Save" }));
    expect(within(dialog).getByText("Enter a name.")).toBeInTheDocument();
    expect(api.find("PATCH", "/api/projects/prj_demo_a")).toHaveLength(0);

    await user.type(input, "تخطيط طوارئ الحج");
    await user.click(within(dialog).getByRole("button", { name: "Save" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
    expect(api.find("PATCH", "/api/projects/prj_demo_a")[0].body).toEqual({ name: "تخطيط طوارئ الحج" });
    expect(rowNames()[0]).toBe("تخطيط طوارئ الحج");

    view.unmount();
    renderIn("en", <ProjectsPage />);
    expect(await screen.findByRole("button", { name: "Rename تخطيط طوارئ الحج" })).toBeInTheDocument();
  });

  it("archive hides the project; restore from the archived view brings it back", async () => {
    const api = installFakeApi({ projects: seed });
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);

    await user.click(await screen.findByRole("button", { name: `Archive ${demoA}` }));
    await waitFor(() => expect(screen.queryByText(demoA)).not.toBeInTheDocument());
    expect(api.find("POST", "/api/projects/prj_demo_a/archive")).toHaveLength(1);
    expect(api.stored().find((p) => p.id === "prj_demo_a")?.status).toBe("archived");

    await user.click(screen.getByRole("checkbox", { name: "Show archived" }));
    await user.click(screen.getByRole("button", { name: `Restore ${demoA}` }));
    await waitFor(() => expect(api.stored().find((p) => p.id === "prj_demo_a")?.status).toBe("data_preparation"));
    expect(screen.getByRole("button", { name: `Archive ${demoA}` })).toBeInTheDocument();
  });

  it("delete asks first (focus on Cancel), then sends DELETE and removes the row", async () => {
    const api = installFakeApi({ projects: seed });
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);

    await user.click(await screen.findByRole("button", { name: `Delete ${demoA}` }));
    const dialog = await screen.findByRole("alertdialog", { name: `Delete “${demoA}”?` });
    expect(within(dialog).getByRole("button", { name: "Cancel" })).toHaveFocus();
    await user.click(within(dialog).getByRole("button", { name: "Cancel" }));
    expect(api.find("DELETE", "/api/projects/prj_demo_a")).toHaveLength(0);

    await user.click(screen.getByRole("button", { name: `Delete ${demoA}` }));
    await user.click(within(await screen.findByRole("alertdialog")).getByRole("button", { name: "Delete" }));
    await waitFor(() => expect(screen.queryByText(demoA)).not.toBeInTheDocument());
    expect(api.find("DELETE", "/api/projects/prj_demo_a")).toHaveLength(1);
    expect(api.stored().some((p) => p.id === "prj_demo_a")).toBe(false);
  });

  it("a failed delete keeps the dialog open and shows the error", async () => {
    installFakeApi({
      projects: seed,
      intercept: (call) =>
        call.method === "DELETE"
          ? new Response(JSON.stringify({ ok: false, error: { code: "UNKNOWN", message: "db down" }, requestId: "r1" }), {
              status: 503,
            })
          : undefined,
    });
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);

    await user.click(await screen.findByRole("button", { name: `Delete ${demoA}` }));
    await user.click(within(await screen.findByRole("alertdialog")).getByRole("button", { name: "Delete" }));
    expect(await screen.findByText("Reference: r1")).toBeInTheDocument();
    expect(screen.getByRole("alertdialog")).toBeInTheDocument();
    expect(screen.getByText(demoA)).toBeInTheDocument();
  });

  it("no projects → empty state with one CTA", async () => {
    installFakeApi({ projects: [] });
    renderIn("en", <ProjectsPage />);
    expect(await screen.findByRole("heading", { name: "No projects yet" })).toBeInTheDocument();
    expect(screen.getAllByRole("link", { name: "New project" })[0]).toHaveAttribute("href", "/projects/new");
  });

  it("API unavailable → page ErrorState with Retry, then the list", async () => {
    let down = true;
    installFakeApi({
      projects: seed,
      intercept: () => (down ? new Response("Bad gateway", { status: 502 }) : undefined),
    });
    const user = userEvent.setup();
    renderIn("en", <ProjectsPage />);

    expect(await screen.findByRole("heading", { name: "Something went wrong" })).toBeInTheDocument();
    down = false;
    await user.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("table", { name: "Projects" })).toBeInTheDocument();
  });
});
