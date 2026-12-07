/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/landing.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.7 Landing page (P0, 2 h)
 * Priority: P0
 * Scheduled Date: Sun 6 Dec 2026 (Day 6)
 * Status: Implemented — WBS 1.3.7 (Sun 6 Dec)
 *
 * Purpose: Frontend test placeholder: Landing sections EN/AR; Enter Workspace → /dashboard; no
 *   login link.
 *
 * Responsibilities:
 *   - Landing sections EN/AR; Enter Workspace → /dashboard; no login link.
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
 *   - [WBS 1.3.7 depends on] 1.3.2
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
 *   - [WBS 1.3.7] Enter Workspace → /dashboard; a11y ≥ 90; full Arabic version.
 *
 * Testing Instructions:
 *   - [WBS 1.3.7] Visual review EN/AR.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

// WBS 1.3.7 Landing page: every section in EN and AR, Enter workspace → /dashboard, no login link.

import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { describe, expect, it, vi } from "vitest";
import LandingPage from "@/app/page";
import { ProductPreview, landingSectionIds, previewTabs, saudiRules } from "@/features/platform";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: vi.fn(), push: vi.fn() }),
  usePathname: () => "/",
}));

const catalogs = { en, ar } as const;

function renderLanding(locale: "en" | "ar", ui: React.ReactNode = <LandingPage />) {
  document.documentElement.lang = locale;
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: catalogs[locale] }} timeZone="UTC">
      {ui}
    </NextIntlClientProvider>,
  );
}

/** Flattens a message tree to its leaf key paths. */
function keys(tree: unknown, prefix = ""): string[] {
  if (typeof tree !== "object" || tree === null) return [prefix];
  return Object.entries(tree).flatMap(([k, v]) => keys(v, prefix ? `${prefix}.${k}` : k));
}

describe.each(["en", "ar"] as const)("Landing page (%s)", (locale) => {
  const t = catalogs[locale].landing;

  it("renders every required section", () => {
    renderLanding(locale);
    expect(screen.getByRole("heading", { level: 1, name: t.headline })).toBeInTheDocument();
    for (const title of [
      t.explanation.title,
      t.capabilities.title,
      t.howItWorks.title,
      t.saudiData.title,
      t.cta.title,
    ]) {
      expect(screen.getByRole("heading", { level: 2, name: title })).toBeInTheDocument();
    }
    expect(screen.getByRole("heading", { level: 3, name: t.capabilities.discovery.title })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 3, name: t.capabilities.watchMeWork.title })).toBeInTheDocument();
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("contentinfo")).toBeInTheDocument();
  });

  it("lists the five steps in order", () => {
    renderLanding(locale);
    const section = document.getElementById(landingSectionIds.howItWorks)!;
    const steps = within(section).getAllByRole("heading", { level: 3 }).map((h) => h.textContent);
    expect(steps).toEqual(["ask", "test", "connect", "diagnose", "report"].map((s) => t.howItWorks.steps[s as keyof typeof t.howItWorks.steps].title));
  });

  it("shows the Saudi data rules table", () => {
    renderLanding(locale);
    const table = screen.getByRole("table", { name: t.saudiData.tableCaption });
    expect(within(table).getAllByRole("rowheader")).toHaveLength(saudiRules.length);
    expect(within(table).getByText(t.saudiData.rules.hijri)).toBeInTheDocument();
    expect(within(table).getByText(t.saudiData.after.pii)).toBeInTheDocument();
  });

  it("sends every Enter workspace link to /dashboard", () => {
    renderLanding(locale);
    const ctas = screen.getAllByRole("link", { name: new RegExp(t.enterWorkspace) });
    expect(ctas.length).toBeGreaterThanOrEqual(3);
    for (const cta of ctas) expect(cta).toHaveAttribute("href", "/dashboard");
  });

  it("links section anchors to existing sections", () => {
    renderLanding(locale);
    const nav = screen.getByRole("navigation", { name: t.nav.label });
    for (const link of within(nav).getAllByRole("link")) {
      const id = link.getAttribute("href")!.slice(1);
      expect(document.getElementById(id)).not.toBeNull();
    }
    expect(screen.getByRole("link", { name: catalogs[locale].shell.skipToContent })).toHaveAttribute("href", "#content");
    expect(document.getElementById("content")).not.toBeNull();
  });

  it("has no login, register or account link", () => {
    renderLanding(locale);
    const hrefs = screen.getAllByRole("link").map((a) => a.getAttribute("href") ?? "");
    expect(hrefs.filter((h) => /login|sign-?in|sign-?up|register|account/i.test(h))).toEqual([]);
    const labels = screen.getAllByRole("link").map((a) => a.textContent ?? "");
    expect(labels.filter((l) => /log ?in|sign ?(in|up)|register|تسجيل الدخول/i.test(l))).toEqual([]);
  });
});

describe("Landing branding keeps accessible names", () => {
  it("names the logo link with the app name", () => {
    renderLanding("en");
    const banner = screen.getByRole("banner");
    const home = within(banner).getAllByRole("link").find((a) => a.getAttribute("href") === "/")!;
    expect(home).toHaveAccessibleName(catalogs.en.app.name);
  });

  it("uses no glass (backdrop blur) on the navbar", () => {
    renderLanding("en");
    expect(screen.getByRole("banner").className).not.toMatch(/backdrop-blur/);
  });
});

describe("Landing translations", () => {
  it("has a full Arabic version of every English landing string", () => {
    expect(keys(ar.landing).sort()).toEqual(keys(en.landing).sort());
    for (const key of keys(ar.landing)) {
      const value = key.split(".").reduce<unknown>((o, k) => (o as Record<string, unknown>)[k], ar.landing);
      expect(value, key).toMatch(/[؀-ۿ]/);
    }
  });
});

// WBS 1.3.8 Landing interactive preview: tabs are keyboard accessible in both directions.
describe.each(["en", "ar"] as const)("Product preview (%s)", (locale) => {
  const p = catalogs[locale].landing.preview;
  // Arrow keys follow reading direction: "next" is ArrowRight in English and ArrowLeft in Arabic.
  const next = locale === "ar" ? "{ArrowLeft}" : "{ArrowRight}";
  const previous = locale === "ar" ? "{ArrowRight}" : "{ArrowLeft}";

  it("shows one tab per screen with the interview selected", () => {
    renderLanding(locale);
    const list = screen.getByRole("tablist", { name: p.tabsLabel });
    const tabs = within(list).getAllByRole("tab");
    expect(tabs.map((tab) => tab.textContent)).toEqual(previewTabs.map((key) => p.tabs[key]));
    expect(tabs[0]).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("tabpanel")).toHaveTextContent(p.interview.statementTitle);
    expect(within(screen.getByRole("tabpanel")).getByText(catalogs[locale].origin.simulated)).toBeInTheDocument();
  });

  it("moves between tabs with the arrow keys, Home and End", async () => {
    const user = userEvent.setup();
    renderLanding(locale, <ProductPreview />);
    await user.tab();
    expect(screen.getByRole("tab", { name: p.tabs.interview })).toHaveFocus();

    await user.keyboard(next);
    expect(screen.getByRole("tab", { name: p.tabs.cleaning })).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("tabpanel")).toHaveTextContent(p.cleaning.caption);

    await user.keyboard("{End}");
    expect(screen.getByRole("tab", { name: p.tabs.timeline })).toHaveFocus();
    expect(screen.getByRole("tabpanel")).toHaveTextContent(p.timeline.title);

    await user.keyboard(previous);
    expect(screen.getByRole("tab", { name: p.tabs.cleaning })).toHaveAttribute("aria-selected", "true");

    await user.keyboard("{Home}");
    expect(screen.getByRole("tab", { name: p.tabs.interview })).toHaveAttribute("aria-selected", "true");

    // Tab leaves the tab list and lands on the active panel.
    await user.tab();
    expect(screen.getByRole("tabpanel")).toHaveFocus();
  });

  it("shows a real screenshot instead of the simulated preview when one is given", () => {
    renderLanding(
      locale,
      <ProductPreview screenshots={{ interview: { src: "/landing/interview.png", width: 1280, height: 800 } }} />,
    );
    const panel = screen.getByRole("tabpanel");
    expect(within(panel).getByRole("img", { name: p.alt.interview })).toBeInTheDocument();
    expect(within(panel).queryByText(catalogs[locale].origin.simulated)).toBeNull();
  });
});
