/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/shell.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.1 App shell: sidebar, header, breadcrumbs, language switch (P0, 2 h); 1.1.4
 *   Design tokens, i18n/RTL, ModuleShell, event stub (P0, 2.5 h)
 * Priority: P0
 * Scheduled Date: Tue 1 Dec – Thu 3 Dec 2026 (Days 1–3)
 * Status: Implemented — 1.1.4 locale/ModuleShell tests (Day 1) + 1.3.1 AppShell nav, keyboard, RTL
 *
 * Purpose: Frontend test placeholder: Navigation and language switch (dir flips, persists).
 *
 * Responsibilities:
 *   - Navigation and language switch (dir flips, persists).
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
 *   - [WBS 1.3.1 depends on] 1.1.4
 *   - [WBS 1.1.4 depends on] 1.1.2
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
 *   - [WBS 1.3.1] Swap needs zero module changes; keyboard reachable; RTL correct.
 *   - [WBS 1.1.4] Locale switch flips dir/fonts and persists; modules render in ModuleShell;
 *     events.emit() accepts AgentEvent.
 *
 * Testing Instructions:
 *   - [WBS 1.3.1] Nav + language switch tests.
 *   - [WBS 1.1.4] Locale persistence test.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { AppShell, sidebarCollapsedKey } from "@/components/layout/AppShell";
import { Breadcrumbs } from "@/components/layout/Breadcrumbs";
import { LanguageSwitch } from "@/components/layout/LanguageSwitch";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { isActivePath, Sidebar } from "@/components/layout/Sidebar";
import { dirOf, localeCookie, resolveLocale } from "@/i18n/config";
import { themeCookie } from "@/lib/theme";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";

const nav = vi.hoisted(() => ({ refresh: vi.fn(), pathname: "/dashboard" }));
const { refresh } = nav;
vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: nav.refresh }),
  usePathname: () => nav.pathname,
}));

function renderIn(locale: "en" | "ar", ui: React.ReactNode) {
  const messages = { platform: locale === "ar" ? ar : en };
  return render(
    <NextIntlClientProvider locale={locale} messages={messages}>
      {ui}
    </NextIntlClientProvider>,
  );
}

function keysOf(obj: Record<string, unknown>, prefix = ""): string[] {
  return Object.entries(obj).flatMap(([k, v]) =>
    v && typeof v === "object" ? keysOf(v as Record<string, unknown>, `${prefix}${k}.`) : [`${prefix}${k}`],
  );
}

describe("i18n config", () => {
  it("maps locales to direction", () => {
    expect(dirOf("ar")).toBe("rtl");
    expect(dirOf("en")).toBe("ltr");
  });

  it("falls back to the default locale for unsupported cookie values", () => {
    expect(resolveLocale("ar")).toBe("ar");
    expect(resolveLocale("fr")).toBe("en");
    expect(resolveLocale(undefined)).toBe("en");
  });

  it("has the same platform message keys in Arabic and English", () => {
    expect(keysOf(ar).sort()).toEqual(keysOf(en).sort());
  });
});

describe("LanguageSwitch", () => {
  beforeEach(() => {
    document.cookie = `${localeCookie}=; max-age=0; path=/`;
    document.documentElement.lang = "en";
    document.documentElement.dir = "ltr";
    refresh.mockClear();
  });

  it("switches to Arabic: persists the cookie, flips dir and refreshes", async () => {
    renderIn("en", <LanguageSwitch />);
    await userEvent.click(screen.getByRole("button", { name: /العربية/ }));

    expect(document.cookie).toContain(`${localeCookie}=ar`);
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ar");
    expect(refresh).toHaveBeenCalledOnce();
  });

  it("switches back to English", async () => {
    renderIn("ar", <LanguageSwitch />);
    await userEvent.click(screen.getByRole("button", { name: /English/ }));

    expect(document.cookie).toContain(`${localeCookie}=en`);
    expect(document.documentElement.dir).toBe("ltr");
  });
});

describe("ModuleShell", () => {
  it.each(["en", "ar"] as const)("renders title, breadcrumbs, actions and content in %s", (locale) => {
    renderIn(
      locale,
      <ModuleShell
        title="Module title"
        description="Short description"
        breadcrumbs={[{ label: "Projects", href: "/projects" }, { label: "Current" }]}
        actions={<button type="button">Act</button>}
      >
        <p>Body</p>
      </ModuleShell>,
    );

    expect(screen.getByRole("heading", { level: 1, name: "Module title" })).toBeInTheDocument();
    expect(screen.getByText("Short description")).toBeInTheDocument();
    const crumbs = screen.getByRole("navigation", { name: (locale === "ar" ? ar : en).shell.breadcrumbs });
    expect(within(crumbs).getByRole("link", { name: "Projects" })).toHaveAttribute("href", "/projects");
    expect(within(crumbs).getByText("Current")).toHaveAttribute("aria-current", "page");
    expect(screen.getByRole("group", { name: (locale === "ar" ? ar : en).shell.actions })).toContainElement(
      screen.getByRole("button", { name: "Act" }),
    );
    expect(screen.getByText("Body")).toBeInTheDocument();
  });

  it("omits breadcrumbs and actions when not given", () => {
    renderIn("en", <ModuleShell title="Only title">x</ModuleShell>);
    expect(screen.queryByRole("navigation", { name: en.shell.breadcrumbs })).not.toBeInTheDocument();
    expect(screen.queryByRole("group", { name: en.shell.actions })).not.toBeInTheDocument();
  });
});

// ── AppShell (WBS 1.3.1) ─────────────────────────────────────────────────────

const messagesOf = (locale: "en" | "ar") => (locale === "ar" ? ar : en);

function renderShell(locale: "en" | "ar" = "en", pathname = "/dashboard") {
  nav.pathname = pathname;
  return renderIn(
    locale,
    <AppShell title="Page" breadcrumbs={[{ label: "Projects", href: "/projects" }, { label: "Here" }]}>
      <p>Body</p>
    </AppShell>,
  );
}

describe("AppShell navigation", () => {
  beforeEach(() => window.localStorage.clear());

  it.each(["en", "ar"] as const)("lists the four sections with translated labels in %s", (locale) => {
    renderShell(locale);
    const m = messagesOf(locale);
    const sidebarNav = screen.getAllByRole("navigation", { name: m.shell.primaryNav })[0];
    const links = within(sidebarNav).getAllByRole("link");
    expect(links.map((l) => l.getAttribute("href"))).toEqual(["/dashboard", "/projects", "/automations", "/settings"]);
    expect(links.map((l) => l.textContent)).toEqual([m.nav.dashboard, m.nav.projects, m.nav.automations, m.nav.settings]);
    expect(within(sidebarNav).queryByText(/log ?in|sign ?in|account/i)).not.toBeInTheDocument();
  });

  it.each([
    ["/dashboard", "/dashboard"],
    ["/projects", "/projects"],
    ["/projects/prj_1/data", "/projects"],
    ["/automations/wf_1/analysis", "/automations"],
    ["/settings", "/settings"],
  ])("marks the active section for %s", (pathname, activeHref) => {
    renderShell("en", pathname);
    const current = screen.getAllByRole("link").filter((l) => l.getAttribute("aria-current") === "page");
    expect(current.map((l) => l.getAttribute("href"))).toEqual([activeHref]);
  });

  it("has landmarks: banner, main content and a skip link to it", () => {
    renderShell();
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("main")).toHaveAttribute("id", "content");
    expect(screen.getByRole("link", { name: en.shell.skipToContent })).toHaveAttribute("href", "#content");
    expect(screen.getByRole("heading", { level: 1, name: "Page" })).toBeInTheDocument();
  });

  it("is keyboard reachable: skip link, logo, every section, collapse, then the header controls", async () => {
    renderShell();
    const user = userEvent.setup();
    const order: string[] = [];
    for (let i = 0; i < 12; i++) {
      await user.tab();
      const el = document.activeElement as HTMLElement;
      order.push(el.getAttribute("aria-label") ?? el.textContent ?? "");
    }
    expect(order.slice(0, 7)).toEqual([
      en.shell.skipToContent,
      en.app.name,
      en.nav.dashboard,
      en.nav.projects,
      en.nav.automations,
      en.nav.settings,
      en.shell.collapseSidebar,
    ]);
    expect(order).toContain(en.shell.openMenu);
    expect(order.some((label) => label.startsWith(en.theme.label))).toBe(true);
    expect(order.some((label) => label.startsWith(en.language.label))).toBe(true);
  });

  it("collapses to an icon rail and remembers it", async () => {
    const { unmount } = renderShell();
    const user = userEvent.setup();
    const toggle = screen.getByRole("button", { name: en.shell.collapseSidebar });
    expect(toggle).toHaveAttribute("aria-expanded", "true");

    await user.click(toggle);
    const expand = screen.getByRole("button", { name: en.shell.expandSidebar });
    expect(expand).toHaveAttribute("aria-expanded", "false");
    expect(window.localStorage.getItem(sidebarCollapsedKey)).toBe("1");
    // Labels stay as accessible names in the rail.
    const sidebar = screen.getByRole("navigation", { name: en.shell.primaryNav });
    expect(within(sidebar).getByRole("link", { name: en.nav.projects })).toBeInTheDocument();

    unmount();
    renderShell();
    expect(await screen.findByRole("button", { name: en.shell.expandSidebar })).toBeInTheDocument();
  });
});

describe("Sidebar branding (Tabayyun)", () => {
  it.each(["en", "ar"] as const)("groups the sections under Workspace and Automate in %s", (locale) => {
    nav.pathname = "/dashboard";
    renderIn(locale, <Sidebar variant="sheet" />);
    const m = messagesOf(locale);
    expect(screen.getByText(m.nav.groups.workspace)).toBeInTheDocument();
    expect(screen.getByText(m.nav.groups.automate)).toBeInTheDocument();
  });

  it("shows the reversed brand symbol", () => {
    nav.pathname = "/dashboard";
    const { container } = renderIn("en", <Sidebar variant="sheet" />);
    const logo = container.querySelector<HTMLImageElement>('img[src*="symbol-reversed"]');
    expect(logo).not.toBeNull();
  });

  it("marks the active item with the Verdigris indicator", () => {
    nav.pathname = "/projects/prj_1";
    renderIn("en", <Sidebar variant="sheet" />);
    const active = screen.getByRole("link", { name: en.nav.projects });
    expect(active.querySelector(".bg-verdigris")).not.toBeNull();
    const other = screen.getByRole("link", { name: en.nav.dashboard });
    expect(other.querySelector(".bg-verdigris")).toBeNull();
  });
});

describe("Header style", () => {
  it("uses no glass (backdrop blur)", () => {
    renderShell();
    expect(screen.getByRole("banner").className).not.toMatch(/backdrop-blur/);
  });
});

describe("AppShell mobile sheet", () => {
  it("opens as a modal, traps focus, closes on Escape and returns focus", async () => {
    renderShell();
    const user = userEvent.setup();
    const menu = screen.getByRole("button", { name: en.shell.openMenu });
    expect(menu).toHaveAttribute("aria-expanded", "false");

    await user.click(menu);
    const sheet = screen.getByRole("dialog", { name: en.shell.primaryNav });
    expect(sheet).toHaveAttribute("aria-modal", "true");
    expect(menu).toHaveAttribute("aria-expanded", "true");
    const close = within(sheet).getByRole("button", { name: en.shell.closeMenu });
    expect(close).toHaveFocus();
    expect(document.body.style.overflow).toBe("hidden");

    // Shift+Tab from the first item wraps to the last link inside the sheet.
    await user.tab({ shift: true });
    expect(within(sheet).getByRole("link", { name: en.nav.settings })).toHaveFocus();
    await user.tab();
    expect(close).toHaveFocus();

    await user.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    expect(menu).toHaveFocus();
    expect(document.body.style.overflow).toBe("");
  });

  it("closes from the close button and when a section is chosen", async () => {
    renderShell();
    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: en.shell.openMenu }));
    await user.click(screen.getByRole("button", { name: en.shell.closeMenu }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: en.shell.openMenu }));
    const sheet = screen.getByRole("dialog");
    within(sheet).getByRole("link", { name: en.nav.projects }).addEventListener("click", (e) => e.preventDefault());
    await user.click(within(sheet).getByRole("link", { name: en.nav.projects }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});

describe("AppShell language and theme", () => {
  beforeEach(() => {
    document.cookie = `${localeCookie}=; max-age=0; path=/`;
    document.cookie = `${themeCookie}=; max-age=0; path=/`;
    delete document.documentElement.dataset.theme;
    document.documentElement.dir = "ltr";
    refresh.mockClear();
  });

  it("switches language from the header: cookie, dir flips, server refresh", async () => {
    renderShell("en");
    await userEvent.click(within(screen.getByRole("banner")).getByRole("button", { name: /العربية/ }));
    expect(document.cookie).toContain(`${localeCookie}=ar`);
    expect(document.documentElement.dir).toBe("rtl");
    expect(refresh).toHaveBeenCalledOnce();
  });

  it("renders the Arabic shell with Arabic labels and an English switch", () => {
    renderShell("ar");
    expect(screen.getByRole("link", { name: ar.shell.skipToContent })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: ar.shell.openMenu })).toBeInTheDocument();
    const switchButton = screen.getByRole("button", { name: /English/ });
    expect(switchButton).toHaveAttribute("lang", "en");
  });

  it("cycles the theme light → dark → system and persists it", async () => {
    renderShell();
    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: `${en.theme.label}: ${en.theme.system}` }));
    expect(document.documentElement.dataset.theme).toBe("light");
    expect(document.cookie).toContain(`${themeCookie}=light`);
    await user.click(screen.getByRole("button", { name: `${en.theme.label}: ${en.theme.light}` }));
    expect(document.documentElement.dataset.theme).toBe("dark");
    await user.click(screen.getByRole("button", { name: `${en.theme.label}: ${en.theme.dark}` }));
    expect(document.documentElement.dataset.theme).toBeUndefined();
    expect(document.cookie).toContain(`${themeCookie}=system`);
  });
});

describe("Breadcrumbs", () => {
  it.each([2, 3, 4])("renders %i levels with only the parents as links", (levels) => {
    const items = Array.from({ length: levels }, (_, i) => ({ label: `L${i}`, href: `/l${i}` }));
    renderIn("ar", <Breadcrumbs items={items} />);
    const trail = screen.getByRole("navigation", { name: ar.shell.breadcrumbs });
    expect(within(trail).getAllByRole("link")).toHaveLength(levels - 1);
    expect(within(trail).getByText(`L${levels - 1}`)).toHaveAttribute("aria-current", "page");
  });
});

describe("RTL", () => {
  it("layout components use logical properties only (no left/right utilities)", () => {
    const dir = resolve(__dirname, "../../../components/layout");
    const physical = /\b(?:-?m[lr]|p[lr]|left|right|border-[lr]|rounded-[lr]|text-left|text-right|float-left|float-right)-/;
    const offenders = readdirSync(dir)
      .filter((f) => f.endsWith(".tsx"))
      .flatMap((f) =>
        readFileSync(resolve(dir, f), "utf8")
          .split("\n")
          .filter((line) => /className|cn\(|"[a-z-]/.test(line) && physical.test(line))
          .map((line) => `${f}: ${line.trim()}`),
      );
    expect(offenders).toEqual([]);
  });

  it("isActivePath does not treat prefixes as matches", () => {
    expect(isActivePath("/projects-archive", "/projects")).toBe(false);
    expect(isActivePath(null, "/projects")).toBe(false);
  });
});
