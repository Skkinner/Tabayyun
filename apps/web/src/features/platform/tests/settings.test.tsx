// WBS 1.3.6 Settings page: preferences persist (cookies + localStorage); reset clears only local data.

import { act, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NextIntlClientProvider } from "next-intl";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import ProjectsPage from "@/app/projects/page";
import SettingsPage from "@/app/settings/page";
import { sidebarCollapsedKey } from "@/components/layout/AppShell";
import { usePreferencesStore } from "@/features/platform";
import { emitAgentEvent, getAgentEvents } from "@/lib/agent-events";
import { getProjectRepository, resetMockProjectRepository } from "@/lib/project-repository";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";
import { setDataSources } from "./fake-api";

const nav = vi.hoisted(() => ({ refresh: vi.fn() }));
vi.mock("next/navigation", () => ({
  useRouter: () => ({ refresh: nav.refresh, push: vi.fn() }),
  usePathname: () => "/settings",
}));

function renderIn(locale: "en" | "ar", ui: React.ReactNode) {
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: locale === "ar" ? ar : en }} timeZone="UTC">
      {ui}
    </NextIntlClientProvider>,
  );
}

const cookie = (name: string) =>
  document.cookie
    .split("; ")
    .find((c) => c.startsWith(`${name}=`))
    ?.split("=")[1];

function clearCookies() {
  for (const c of document.cookie.split("; ").filter(Boolean)) {
    document.cookie = `${c.split("=")[0]}=; path=/; max-age=0`;
  }
}

beforeEach(() => {
  clearCookies();
  localStorage.clear();
  usePreferencesStore.getState().reset();
  delete document.documentElement.dataset.theme;
  nav.refresh.mockClear();
  setDataSources({ platform: "mock" });
  resetMockProjectRepository();
});
afterEach(() => vi.unstubAllEnvs());

describe("/settings", () => {
  it("shows language, theme, local data and the link to delete project data", () => {
    renderIn("en", <SettingsPage />);
    expect(screen.getByRole("heading", { level: 1, name: "Settings" })).toBeInTheDocument();
    expect(screen.getByRole("radiogroup", { name: "Language" })).toBeInTheDocument();
    expect(screen.getByRole("radiogroup", { name: "Theme" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Go to Projects" })).toHaveAttribute("href", "/projects");
    // Each language is named in its own language.
    const languages = screen.getByRole("radiogroup", { name: "Language" });
    expect(within(languages).getByText("العربية")).toHaveAttribute("lang", "ar");
  });

  it("theme choice applies at once, persists in a cookie and is checked after a reload", async () => {
    const user = userEvent.setup();
    const view = renderIn("en", <SettingsPage />);
    await user.click(screen.getByRole("radio", { name: "Dark" }));
    expect(document.documentElement.dataset.theme).toBe("dark");
    expect(cookie("talia-theme")).toBe("dark");

    view.unmount();
    renderIn("en", <SettingsPage />);
    await waitFor(() => expect(screen.getByRole("radio", { name: "Dark" })).toBeChecked());
  });

  it("theme radios work with the keyboard", async () => {
    const user = userEvent.setup();
    renderIn("en", <SettingsPage />);
    await waitFor(() => expect(screen.getByRole("radio", { name: "System" })).toBeChecked());
    screen.getByRole("radio", { name: "System" }).focus();
    await user.keyboard("{ArrowLeft}");
    expect(screen.getByRole("radio", { name: "Dark" })).toBeChecked();
    expect(cookie("talia-theme")).toBe("dark");
  });

  it("language choice saves the locale cookie, flips dir and re-renders", async () => {
    const user = userEvent.setup();
    renderIn("en", <SettingsPage />);
    await user.click(screen.getByRole("radio", { name: "العربية" }));
    expect(cookie("NEXT_LOCALE")).toBe("ar");
    expect(document.documentElement.dir).toBe("rtl");
    expect(document.documentElement.lang).toBe("ar");
    expect(nav.refresh).toHaveBeenCalled();
  });

  it("renders in Arabic", () => {
    renderIn("ar", <SettingsPage />);
    expect(screen.getByRole("heading", { level: 1, name: ar.nav.settings })).toBeInTheDocument();
    expect(screen.getByRole("radiogroup", { name: ar.settings.theme.title })).toBeInTheDocument();
    expect(screen.getByRole("radio", { name: "العربية" })).toBeChecked();
  });

  it("reset asks first, then clears only local data and never calls the server", async () => {
    const fetchSpy = vi.fn();
    vi.stubGlobal("fetch", fetchSpy);
    document.cookie = "NEXT_LOCALE=ar; path=/";
    document.cookie = "talia-theme=dark; path=/";
    localStorage.setItem(sidebarCollapsedKey, "1");
    usePreferencesStore.getState().setProjectsView("cards");
    await getProjectRepository().remove("prj_demo_a");
    act(() => emitAgentEvent({ agent: "cleaning", scope: {}, action: "x", status: "running", simulated: true }));

    const user = userEvent.setup();
    renderIn("en", <SettingsPage />);
    await user.click(screen.getByRole("button", { name: "Reset local data" }));
    const dialog = await screen.findByRole("alertdialog", { name: "Reset local data?" });
    expect(within(dialog).getByText(/Projects saved on the server are kept/)).toBeInTheDocument();
    expect(within(dialog).getByRole("button", { name: "Cancel" })).toHaveFocus();
    await user.click(within(dialog).getByRole("button", { name: "Reset" }));

    await waitFor(() => expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument());
    expect(cookie("NEXT_LOCALE")).toBeUndefined();
    expect(cookie("talia-theme")).toBe("system");
    expect(localStorage.getItem(sidebarCollapsedKey)).toBeNull();
    expect(usePreferencesStore.getState().projectsView).toBeNull();
    expect(await getProjectRepository().get("prj_demo_a")).toBeDefined(); // demo data restored
    expect(getAgentEvents()).toHaveLength(0);
    expect(fetchSpy).not.toHaveBeenCalled();
    expect(nav.refresh).toHaveBeenCalled();
    vi.unstubAllGlobals();
  });
});

describe("projects view preference", () => {
  it("is remembered across visits", async () => {
    const user = userEvent.setup();
    const view = renderIn("en", <ProjectsPage />);
    await user.click(await screen.findByRole("button", { name: "Cards" }));
    expect(JSON.parse(localStorage.getItem("talia-preferences")!).state.projectsView).toBe("cards");

    view.unmount();
    renderIn("en", <ProjectsPage />);
    await waitFor(() => expect(screen.getByRole("button", { name: "Cards" })).toHaveAttribute("aria-pressed", "true"));
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
  });
});
