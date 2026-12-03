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
 * Status: In progress — 1.1.4 locale/ModuleShell tests done (Day 1); nav tests with 1.3.1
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
import { LanguageSwitch } from "@/components/layout/LanguageSwitch";
import { ModuleShell } from "@/components/layout/ModuleShell";
import { dirOf, localeCookie, resolveLocale } from "@/i18n/config";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";

const refresh = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ refresh }) }));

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
