/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/shared-components.test.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 render tests per component, EN + AR
 *
 * Purpose: Frontend test placeholder: Render tests per shared component variant.
 *
 * Responsibilities:
 *   - Render tests per shared component variant.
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
 *   - [WBS 1.3.2 depends on] 1.3.1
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
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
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
import { describe, expect, it, vi } from "vitest";
import { AiBadge } from "@/components/shared/AiBadge";
import { ConfirmDialog } from "@/components/shared/ConfirmDialog";
import { DataTable, dataTableColumns } from "@/components/shared/DataTable";
import { EmptyState } from "@/components/shared/EmptyState";
import { ErrorState, errorCodes } from "@/components/shared/ErrorState";
import { type DropzoneFile, FileDropzone, dropzonePresets, validateFiles } from "@/components/shared/FileDropzone";
import { HumanApprovalPanel } from "@/components/shared/HumanApprovalPanel";
import { MetricCard } from "@/components/shared/MetricCard";
import { ProgressBar } from "@/components/shared/ProgressBar";
import { SimulatedBanner } from "@/components/shared/SimulatedBanner";
import { Skeleton } from "@/components/shared/Skeleton";
import { StatusBadge } from "@/components/shared/StatusBadge";
import { Stepper } from "@/components/shared/Stepper";
import type { HumanApprovalRequest } from "@/contracts/agents";
import type { DiscoveryStage, StageState } from "@/contracts/project";
import ar from "@/messages/platform/ar.json";
import en from "@/messages/platform/en.json";

type Locale = "en" | "ar";
const LOCALES: Locale[] = ["en", "ar"];
const msgs = (l: Locale) => (l === "ar" ? ar : en);

function renderIn(locale: Locale, ui: React.ReactNode) {
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  return render(
    <NextIntlClientProvider locale={locale} messages={{ platform: msgs(locale) }}>
      {ui}
    </NextIntlClientProvider>,
  );
}

const MB = 1024 * 1024;
function file(name: string, size = 10, type = "") {
  const f = new File(["x".repeat(Math.min(size, 64))], name, { type, lastModified: 1 });
  Object.defineProperty(f, "size", { value: size });
  return f;
}

// ── Badges and banners ───────────────────────────────────────────────────────

describe("StatusBadge", () => {
  it.each(["success", "info", "warning", "error", "neutral", "simulated"] as const)("renders %s with text", (v) => {
    renderIn("en", <StatusBadge variant={v}>Label {v}</StatusBadge>);
    expect(screen.getByText(`Label ${v}`)).toBeInTheDocument();
  });
});

describe("AiBadge", () => {
  it.each(LOCALES)("labels AI and simulated output in %s, nothing for computed/user", (locale) => {
    const m = msgs(locale);
    const { rerender } = renderIn(locale, <AiBadge origin="ai" />);
    expect(screen.getByText(m.origin.ai)).toHaveAttribute("title", m.origin.aiHint);
    const wrap = (ui: React.ReactNode) => (
      <NextIntlClientProvider locale={locale} messages={{ platform: m }}>
        {ui}
      </NextIntlClientProvider>
    );
    rerender(wrap(<AiBadge origin="simulated" />));
    expect(screen.getByText(m.origin.simulated)).toBeInTheDocument();
    rerender(wrap(<AiBadge origin="computed" />));
    expect(screen.queryByText(m.origin.ai)).not.toBeInTheDocument();
    expect(screen.queryByText(m.origin.simulated)).not.toBeInTheDocument();
  });

  it("warns in development for an unknown origin", () => {
    const warn = vi.spyOn(console, "warn").mockImplementation(() => {});
    renderIn("en", <AiBadge origin={"robot" as never} />);
    expect(warn).toHaveBeenCalledOnce();
    warn.mockRestore();
  });
});

describe("SimulatedBanner", () => {
  it("shows in mock mode and hides in live mode", () => {
    const { rerender } = renderIn("ar", <SimulatedBanner simulated />);
    expect(screen.getByRole("note")).toHaveTextContent(ar.simulatedBanner.title);
    rerender(
      <NextIntlClientProvider locale="ar" messages={{ platform: ar }}>
        <SimulatedBanner simulated={false} />
      </NextIntlClientProvider>,
    );
    expect(screen.queryByRole("note")).not.toBeInTheDocument();
  });
});

// ── MetricCard, ProgressBar, Stepper ─────────────────────────────────────────

describe("MetricCard", () => {
  it.each(LOCALES)("reads label and value together, with delta and badge, in %s", (locale) => {
    renderIn(
      locale,
      <MetricCard
        label="Data quality score (prototype)"
        value="71"
        delta={{ value: "+4", direction: "up", positive: true }}
        origin="simulated"
        href="/projects/p1/quality"
      />,
    );
    const term = screen.getByText("Data quality score (prototype)");
    expect(term.tagName).toBe("DT");
    expect(term.nextElementSibling).toHaveTextContent("71");
    // The signed value is wrapped in Unicode isolates (LRI/PDI); compare without them.
    const delta = msgs(locale).metric.delta.replace("{value}", "+4");
    const isolates = new RegExp("[" + String.fromCharCode(0x2066) + "-" + String.fromCharCode(0x2069) + "]", "g");
    expect(
      screen.getByText((_, el) => el?.tagName === "SPAN" && el.textContent?.replace(isolates, "") === delta),
    ).toBeInTheDocument();
    expect(screen.getByText(msgs(locale).origin.simulated)).toBeInTheDocument();
    expect(screen.getByRole("link")).toHaveAttribute("href", "/projects/p1/quality");
  });

  it("shows a skeleton while loading and a dash on error", () => {
    const { rerender } = renderIn("en", <MetricCard label="Rows" value="3,412" loading />);
    expect(screen.getByRole("status")).toHaveAttribute("aria-busy", "true");
    rerender(
      <NextIntlClientProvider locale="en" messages={{ platform: en }}>
        <MetricCard label="Rows" value="3,412" error />
      </NextIntlClientProvider>,
    );
    expect(screen.getByLabelText(en.states.unavailable)).toHaveTextContent("—");
    expect(screen.queryByText("3,412")).not.toBeInTheDocument();
  });
});

describe("ProgressBar", () => {
  it("exposes progressbar semantics for linear progress", () => {
    renderIn("en", <ProgressBar value={42} showValue />);
    const bar = screen.getByRole("progressbar", { name: en.progress.label });
    expect(bar).toHaveAttribute("aria-valuenow", "42");
    expect(screen.getByText("42%")).toBeInTheDocument();
  });

  it.each(LOCALES)("renders stepped progress text in %s", (locale) => {
    renderIn(locale, <ProgressBar steps={{ current: 3, total: 7 }} showValue />);
    const text = msgs(locale).progress.steps.replace("{current}", "3").replace("{total}", "7").replace("{percent}", "43");
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuetext", text);
  });

  it("is indeterminate without a value", () => {
    renderIn("en", <ProgressBar />);
    expect(screen.getByRole("progressbar")).not.toHaveAttribute("aria-valuenow");
  });
});

describe("Stepper", () => {
  const stages: Record<DiscoveryStage, StageState> = {
    interview: "done",
    problem: "done",
    data: "needs_review",
    quality: "in_progress",
    cleaning: "not_started",
    integration: "skipped",
    feasibility: "not_started",
    report: "not_started",
  };

  it.each(LOCALES)("shows 8 stages; done and needs-review link back, future ones don't (%s)", (locale) => {
    const m = msgs(locale);
    renderIn(locale, <Stepper stages={stages} current="quality" hrefFor={(s) => `/projects/p1/${s}`} />);
    const nav = screen.getByRole("navigation", { name: m.stepper.label });
    expect(within(nav).getAllByRole("listitem")).toHaveLength(8);
    const links = within(nav).getAllByRole("link");
    expect(links.map((l) => l.getAttribute("href"))).toEqual([
      "/projects/p1/interview",
      "/projects/p1/problem",
      "/projects/p1/data",
    ]);
    expect(within(nav).getByText(m.stepper.stages.quality).parentElement).toHaveAttribute("aria-current", "step");
    expect(within(nav).getByText(m.stepper.stages.report).parentElement).toHaveAttribute("aria-disabled", "true");
    expect(within(nav).getByText(`(${m.stepper.needsReview})`)).toBeInTheDocument();
  });
});

// ── Skeleton, EmptyState, ErrorState ─────────────────────────────────────────

describe("Skeleton", () => {
  it.each(["block", "text", "card", "table"] as const)("renders %s as a busy status", (variant) => {
    renderIn("ar", <Skeleton variant={variant} />);
    const status = screen.getByRole("status");
    expect(status).toHaveAttribute("aria-busy", "true");
    expect(status).toHaveTextContent(ar.states.loading);
  });
});

describe("EmptyState", () => {
  it.each(["first-time", "filtered", "error"] as const)("renders %s with a heading and one CTA", (variant) => {
    renderIn(
      "en",
      <EmptyState
        variant={variant}
        title="No projects yet"
        description="Start with a business question."
        action={<button type="button">New AI project</button>}
        headingLevel={2}
      />,
    );
    expect(screen.getByRole("heading", { level: 2, name: "No projects yet" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "New AI project" })).toBeInTheDocument();
  });
});

describe("ErrorState", () => {
  it("has a translated message for every ErrorCode in both languages", () => {
    for (const code of errorCodes) {
      expect(en.errors[code]).toBeTruthy();
      expect(ar.errors[code]).toBeTruthy();
    }
  });

  it.each(LOCALES)("maps the code, announces it and retries (%s)", async (locale) => {
    const m = msgs(locale);
    const retry = vi.fn();
    renderIn(locale, <ErrorState code="FILE_TOO_LARGE" onRetry={retry} requestId="req_1" />);
    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent(m.errors.FILE_TOO_LARGE);
    expect(alert).toHaveTextContent("req_1");
    await userEvent.click(screen.getByRole("button", { name: m.states.retry }));
    expect(retry).toHaveBeenCalledOnce();
  });

  it("page variant has a heading; unknown codes fall back to UNKNOWN", () => {
    renderIn("en", <ErrorState variant="page" code={"WHAT" as never} />);
    expect(screen.getByRole("heading", { name: en.states.errorTitle })).toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent(en.errors.UNKNOWN);
  });
});

// ── FileDropzone ─────────────────────────────────────────────────────────────

describe("validateFiles", () => {
  it("rejects wrong type, empty, too large, duplicates and over-count with reasons", () => {
    const existing = [file("a.csv", 100)];
    const { accepted, rejected } = validateFiles(
      [file("b.xlsx", 100), file("evil.exe", 100), file("empty.csv", 0), file("big.pdf", 26 * MB), file("a.csv", 100), file("c.csv", 100)],
      existing,
      { ...dropzonePresets.data, maxFiles: 2 },
    );
    expect(accepted.map((f) => f.name)).toEqual(["b.xlsx"]);
    expect(rejected).toEqual([
      { name: "evil.exe", reason: "type" },
      { name: "empty.csv", reason: "empty" },
      { name: "big.pdf", reason: "size" },
      { name: "a.csv", reason: "duplicate" },
      { name: "c.csv", reason: "count" },
    ]);
  });

  it("matches extensions case-insensitively", () => {
    expect(validateFiles([file("SHOT.PNG", 5)], [], dropzonePresets.images).accepted).toHaveLength(1);
  });
});

function Dropzone(props: { locale?: Locale; initial?: DropzoneFile[]; preset?: keyof typeof dropzonePresets }) {
  const [value, setValue] = useStateForTest<DropzoneFile[]>(props.initial ?? []);
  return <FileDropzone {...dropzonePresets[props.preset ?? "data"]} value={value} onChange={setValue} />;
}

// Small local state hook so the controlled component can be driven from tests.
import { useState as useStateForTest } from "react";

describe("FileDropzone", () => {
  it.each(LOCALES)("adds valid files, lists rejected ones with reasons and keeps valid ones (%s)", async (locale) => {
    const m = msgs(locale);
    const { container } = renderIn(locale, <Dropzone />);
    const input = container.querySelector('input[type="file"]') as HTMLInputElement;
    const user = userEvent.setup({ applyAccept: false });

    await user.upload(input, [file("visits.csv", 2 * MB), file("photo.png", 100)]);
    expect(screen.getByText("visits.csv")).toBeInTheDocument();
    const rejected = screen.getByRole("list", { name: m.dropzone.rejected });
    expect(within(rejected).getByText("photo.png")).toBeInTheDocument();
    expect(rejected).toHaveTextContent(m.dropzone.reasons.type);
    expect(screen.getByText(m.dropzone.results.replace("{added}", "1").replace("{rejected}", "1"))).toBeInTheDocument();

    // A later bad drop does not clear the valid file.
    await user.upload(input, [file("huge.csv", 30 * MB)]);
    expect(screen.getByText("visits.csv")).toBeInTheDocument();
    expect(screen.getByRole("list", { name: m.dropzone.rejected })).toHaveTextContent("huge.csv");
  });

  it("has a keyboard-accessible browse button and a remove button per file", async () => {
    renderIn("en", <Dropzone />);
    const browse = screen.getByRole("button", { name: en.dropzone.browse });
    expect(browse).toHaveAccessibleDescription(/CSV, XLSX, PDF/);
    const user = userEvent.setup();
    await user.upload(document.querySelector('input[type="file"]') as HTMLInputElement, file("a.csv", 10));
    await user.click(screen.getByRole("button", { name: en.dropzone.remove.replace("{name}", "a.csv") }));
    expect(screen.queryByText("a.csv")).not.toBeInTheDocument();
  });

  it("disables itself when the file limit is reached (single video)", () => {
    const video = { id: "v1", file: file("routine.mp4", 10), status: "ready" as const };
    renderIn("en", <Dropzone preset="video" initial={[video]} />);
    expect(screen.getByText(en.dropzone.limitReached)).toBeInTheDocument();
    expect(document.querySelector('input[type="file"]')).toBeDisabled();
  });

  it("shows per-file progress while uploading", () => {
    const uploading = { id: "u1", file: file("a.csv", 10), status: "uploading" as const, progress: 40 };
    renderIn("en", <Dropzone initial={[uploading]} />);
    expect(screen.getByRole("progressbar", { name: "a.csv" })).toHaveAttribute("aria-valuenow", "40");
  });
});

// ── ConfirmDialog ────────────────────────────────────────────────────────────

describe("ConfirmDialog", () => {
  it.each(LOCALES)("opens with focus on Cancel, traps focus and confirms explicitly (%s)", async (locale) => {
    const m = msgs(locale);
    const confirm = vi.fn();
    const user = userEvent.setup();
    renderIn(
      locale,
      <ConfirmDialog
        variant="delete"
        title="Delete this project?"
        description="This removes the project and its files. It cannot be undone."
        onConfirm={confirm}
        trigger={<button type="button">Open</button>}
      />,
    );
    await user.click(screen.getByRole("button", { name: "Open" }));
    const dialog = screen.getByRole("alertdialog", { name: "Delete this project?" });
    const cancel = within(dialog).getByRole("button", { name: m.confirm.cancel });
    expect(cancel).toHaveFocus();

    await user.tab();
    expect(within(dialog).getByRole("button", { name: m.confirm.delete })).toHaveFocus();
    await user.tab();
    expect(dialog).toContainElement(document.activeElement as HTMLElement); // focus stays inside

    expect(confirm).not.toHaveBeenCalled();
    await user.click(within(dialog).getByRole("button", { name: m.confirm.delete }));
    expect(confirm).toHaveBeenCalledOnce();
    await waitFor(() => expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument());
  });

  it("Escape cancels; a failing confirm keeps the dialog open", async () => {
    const user = userEvent.setup();
    const failing = vi.fn().mockRejectedValue(new Error("nope"));
    renderIn(
      "en",
      <ConfirmDialog
        variant="reset"
        title="Reset cleaning?"
        description="All steps are undone."
        onConfirm={failing}
        trigger={<button type="button">Open</button>}
      />,
    );
    await user.click(screen.getByRole("button", { name: "Open" }));
    await user.keyboard("{Escape}");
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "Open" }));
    await user.click(screen.getByRole("button", { name: en.confirm.reset }));
    expect(failing).toHaveBeenCalledOnce();
    expect(screen.getByRole("alertdialog")).toBeInTheDocument();
  });
});

// ── HumanApprovalPanel ───────────────────────────────────────────────────────

const baseRequest: HumanApprovalRequest = {
  id: "apr_1",
  agent: "cleaning",
  scope: { projectId: "p1" },
  title: "Ambiguous zeros",
  question: "Does 0 in staff_on_shift mean zero staff or missing? Affects 27 rows.",
  options: [
    { value: "missing", label: "Treat as missing" },
    { value: "zero", label: "Keep as zero" },
  ],
  status: "pending",
};

describe("HumanApprovalPanel", () => {
  it.each(LOCALES)("multi-option: question as heading, records the answer, then read-only (%s)", async (locale) => {
    const m = msgs(locale);
    const onDecide = vi.fn().mockResolvedValue(undefined);
    renderIn(locale, <HumanApprovalPanel request={baseRequest} onDecide={onDecide} />);
    expect(screen.getByRole("heading", { level: 3, name: baseRequest.question })).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Keep as zero" }));
    expect(onDecide).toHaveBeenCalledWith("apr_1", { status: "answered", answer: "zero" });
    expect(await screen.findByRole("status")).toHaveTextContent(m.approval.answered.replace("{answer}", "Keep as zero"));
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  it("binary: approve / reject", async () => {
    const onDecide = vi.fn().mockResolvedValue(undefined);
    renderIn("en", <HumanApprovalPanel request={{ ...baseRequest, options: [] }} onDecide={onDecide} />);
    await userEvent.click(screen.getByRole("button", { name: en.approval.reject }));
    expect(onDecide).toHaveBeenCalledWith("apr_1", { status: "rejected" });
    expect(await screen.findByRole("status")).toHaveTextContent(en.approval.rejected);
  });

  it("free text: sends the trimmed answer", async () => {
    const onDecide = vi.fn().mockResolvedValue(undefined);
    renderIn("ar", <HumanApprovalPanel request={{ ...baseRequest, options: [] }} mode="text" onDecide={onDecide} />);
    const user = userEvent.setup();
    const submit = screen.getByRole("button", { name: ar.approval.submit });
    expect(submit).toBeDisabled();
    await user.type(screen.getByLabelText(ar.approval.answerLabel), "  120 في اليوم ");
    await user.click(submit);
    expect(onDecide).toHaveBeenCalledWith("apr_1", { status: "answered", answer: "120 في اليوم" });
  });

  it("shows an error and stays decidable when saving fails", async () => {
    const onDecide = vi.fn().mockRejectedValueOnce(new Error("500")).mockResolvedValueOnce(undefined);
    renderIn("en", <HumanApprovalPanel request={baseRequest} onDecide={onDecide} />);
    await userEvent.click(screen.getByRole("button", { name: "Treat as missing" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(en.approval.saveFailed);
    await userEvent.click(screen.getByRole("button", { name: "Treat as missing" }));
    expect(await screen.findByRole("status")).toBeInTheDocument();
  });

  it("renders an already decided request read-only", () => {
    renderIn("en", <HumanApprovalPanel request={{ ...baseRequest, status: "approved", decidedAt: "2026-12-03T10:00:00Z" }} />);
    expect(screen.getByRole("status")).toHaveTextContent(en.approval.approved);
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  it("posts to the decide endpoint by default", async () => {
    const decided = { ...baseRequest, status: "answered" as const, answer: "zero" };
    const fetchMock = vi.fn().mockResolvedValue(new Response(JSON.stringify({ ok: true, data: decided, origin: "user", requestId: "r1" })));
    vi.stubGlobal("fetch", fetchMock);
    try {
      renderIn("en", <HumanApprovalPanel request={baseRequest} />);
      await userEvent.click(screen.getByRole("button", { name: "Keep as zero" }));
      await screen.findByRole("status");
      const [url, init] = fetchMock.mock.calls[0];
      expect(String(url)).toMatch(/\/api\/approvals\/apr_1\/decide$/);
      expect(JSON.parse(init.body)).toEqual({ status: "answered", answer: "zero" });
    } finally {
      vi.unstubAllGlobals();
    }
  });
});

// ── DataTable ────────────────────────────────────────────────────────────────

type Visit = { id: string; hospital: string; visits: number };
const col = dataTableColumns<Visit>();
const columns = col.columns([
  col.accessor("hospital", { header: "Hospital" }),
  col.accessor("visits", { header: "Visits", meta: { numeric: true } }),
]);
const rows: Visit[] = [
  { id: "r1", hospital: "King Abdullah", visits: 312 },
  { id: "r2", hospital: "Al Noor", visits: 95 },
  { id: "r3", hospital: "Ajyad", visits: 1200 },
];
const bodyText = () =>
  screen
    .getAllByRole("row")
    .slice(1)
    .map((r) => within(r).getAllByRole("cell").map((c) => c.textContent).join("|"));

describe("DataTable", () => {
  it.each(LOCALES)("plain: table semantics, caption, numbers right-aligned (%s)", (locale) => {
    renderIn(locale, <DataTable caption="ER visits" columns={columns} data={rows} getRowId={(r) => r.id} />);
    const table = screen.getByRole("table", { name: "ER visits" });
    const headers = within(table).getAllByRole("columnheader");
    expect(headers.map((h) => h.getAttribute("scope"))).toEqual(["col", "col"]);
    expect(headers[0]).not.toHaveAttribute("aria-sort");
    expect(within(table).getByText("1200").closest("td")).toHaveClass("text-right");
  });

  it("sortable: toggles aria-sort and reorders rows", async () => {
    const user = userEvent.setup();
    renderIn("en", <DataTable caption="ER visits" columns={columns} data={rows} getRowId={(r) => r.id} sortable />);
    const visits = screen.getByRole("columnheader", { name: /Visits/ });
    expect(visits).toHaveAttribute("aria-sort", "none");
    await user.click(within(visits).getByRole("button"));
    const sorted = visits.getAttribute("aria-sort");
    expect(["ascending", "descending"]).toContain(sorted);
    const order = bodyText().map((r) => r.split("|")[1]);
    expect(order).toEqual(sorted === "ascending" ? ["95", "312", "1200"] : ["1200", "312", "95"]);
  });

  it("selectable: row and select-all checkboxes report ids", async () => {
    const user = userEvent.setup();
    const onSelectionChange = vi.fn();
    renderIn(
      "ar",
      <DataTable
        caption="ER visits"
        columns={columns}
        data={rows}
        getRowId={(r) => r.id}
        selectable
        onSelectionChange={onSelectionChange}
      />,
    );
    await user.click(screen.getAllByRole("checkbox", { name: ar.table.selectRow })[1]);
    expect(onSelectionChange).toHaveBeenLastCalledWith(["r2"]);
    await user.click(screen.getByRole("checkbox", { name: ar.table.selectAll }));
    expect(onSelectionChange).toHaveBeenLastCalledWith(["r1", "r2", "r3"]);
  });

  it("diff-highlight marks changed cells for screen readers too", () => {
    renderIn(
      "en",
      <DataTable caption="Cleaned" columns={columns} data={rows} getRowId={(r) => r.id} isChanged={(r, c) => r.id === "r2" && c === "visits"} />,
    );
    const cell = screen.getByText("95").closest("td") as HTMLElement;
    expect(cell).toHaveTextContent(`(${en.table.changed})`);
    expect(screen.getByText("312").closest("td")).not.toHaveTextContent(en.table.changed);
  });

  it("paginates client-side", async () => {
    const user = userEvent.setup();
    renderIn("en", <DataTable caption="ER visits" columns={columns} data={rows} getRowId={(r) => r.id} pageSize={2} />);
    expect(bodyText()).toHaveLength(2);
    expect(screen.getByText(en.table.page.replace("{page}", "1").replace("{pages}", "2"))).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: en.table.next }));
    expect(bodyText()).toEqual(["Ajyad|1200"]);
    expect(screen.getByRole("button", { name: en.table.next })).toBeDisabled();
  });

  it("loading, error with retry and empty states", async () => {
    const retry = vi.fn();
    const wrap = (ui: React.ReactNode) => (
      <NextIntlClientProvider locale="en" messages={{ platform: en }}>
        {ui}
      </NextIntlClientProvider>
    );
    const { rerender } = renderIn("en", <DataTable caption="T" columns={columns} data={[]} loading />);
    expect(screen.getByRole("table")).toHaveAttribute("aria-busy", "true");

    rerender(wrap(<DataTable caption="T" columns={columns} data={[]} error={{ code: "NOT_FOUND", onRetry: retry }} />));
    expect(screen.getByRole("alert")).toHaveTextContent(en.errors.NOT_FOUND);
    await act(async () => {
      await userEvent.click(screen.getByRole("button", { name: en.states.retry }));
    });
    expect(retry).toHaveBeenCalledOnce();

    rerender(wrap(<DataTable caption="T" columns={columns} data={[]} />));
    expect(screen.getByText(en.table.empty)).toBeInTheDocument();
  });
});
