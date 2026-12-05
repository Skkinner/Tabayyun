/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/tests/api-client.test.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.3 API client and data-source switch (P0, 1 h)
 * Priority: P0
 * Scheduled Date: Fri 4 Dec 2026 (Day 4) · includes Friday 4 Dec half day (~4 h at own time, no
 *   meetings)
 * Status: Implemented — WBS 1.3.3 (Fri 4 Dec)
 *
 * Purpose: Frontend test placeholder: apiFetch envelope parsing and error mapping; dataSource
 *   switch.
 *
 * Responsibilities:
 *   - apiFetch envelope parsing and error mapping; dataSource switch.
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
 *   - [WBS 1.3.3 depends on] 1.2.1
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
 *   - [WBS 1.3.3] Each module flips to API by config only; errors map to ErrorState.
 *
 * Testing Instructions:
 *   - [WBS 1.3.3] Unit tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  ApiRequestError,
  apiFetch,
  apiUpload,
  apiUrl,
  dataSource,
  errorStateProps,
  isRetryable,
  parseApiResponse,
  unwrap,
} from "@/lib/api";
import type { ApiError } from "@/contracts/common";

const json = (body: unknown, status = 200, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...headers } });

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

describe("dataSource (Q07)", () => {
  it("defaults to mock", () => {
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE", "");
    expect(dataSource("discovery")).toBe("mock");
  });

  it("flips every module with the global switch", () => {
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE", "api");
    for (const m of ["platform", "discovery", "data", "wmw"] as const) expect(dataSource(m)).toBe("api");
  });

  it("lets one module override the global value, ignoring case and spaces", () => {
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE", "mock");
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_DATA", " API ");
    expect(dataSource("data")).toBe("api");
    expect(dataSource("wmw")).toBe("mock");
  });

  it("ignores invalid values instead of switching to the API", () => {
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE", "live");
    vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_WMW", "yes");
    expect(dataSource("wmw")).toBe("mock");
  });
});

describe("apiUrl", () => {
  it("joins the base URL, trims slashes and drops empty query values", () => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://localhost:8000/");
    expect(apiUrl("/api/events", { projectId: "p 1", workflowId: undefined, limit: 50 })).toBe(
      "http://localhost:8000/api/events?projectId=p+1&limit=50",
    );
  });

  it("uses same-origin paths when no base URL is set", () => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
    expect(apiUrl("api/projects")).toBe("/api/projects");
  });
});

describe("parseApiResponse", () => {
  it("returns a success envelope as is", () => {
    const res = parseApiResponse<number[]>(200, JSON.stringify({ ok: true, data: [1], origin: "ai", requestId: "r1" }));
    expect(res).toEqual({ ok: true, data: [1], origin: "ai", requestId: "r1" });
  });

  it("keeps the server error code and adds status + retryable", () => {
    const res = parseApiResponse(413, JSON.stringify({ ok: false, error: { code: "FILE_TOO_LARGE", message: "Too big" }, requestId: "r2" }));
    expect(res.ok).toBe(false);
    const err = res as ApiError;
    expect(err.error.code).toBe("FILE_TOO_LARGE");
    expect(err.error.details).toMatchObject({ status: 413, retryable: false });
    expect(err.requestId).toBe("r2");
  });

  it("treats 204 / empty bodies as success with no data", () => {
    expect(parseApiResponse(204, "", "rid")).toEqual({ ok: true, data: undefined, origin: "computed", requestId: "rid" });
  });

  it.each([
    [404, "NOT_FOUND", false],
    [422, "VALIDATION", false],
    [415, "UNSUPPORTED_FILE", false],
    [502, "UNKNOWN", true],
    [429, "UNKNOWN", true],
  ])("maps a non-envelope %i to %s", (status, code, retryable) => {
    const res = parseApiResponse(status, "<html>Bad gateway</html>") as ApiError;
    expect(res.error.code).toBe(code);
    expect(isRetryable(res)).toBe(retryable);
  });

  it("flags non-JSON success answers (e.g. a proxy page) as UNKNOWN", () => {
    const res = parseApiResponse(200, "<html></html>") as ApiError;
    expect(res.error).toMatchObject({ code: "UNKNOWN", details: { reason: "invalid_response" } });
  });
});

describe("apiFetch", () => {
  beforeEach(() => vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://api.test"));

  it("sends JSON bodies and reads the request id header", async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ ok: true, data: { id: "p1" }, origin: "user" }, 201, { "X-Request-ID": "hdr" }));
    vi.stubGlobal("fetch", fetchMock);
    const res = await apiFetch<{ id: string }>("/api/projects", { method: "POST", json: { name: "A" }, query: { x: 1 } });
    expect(res).toEqual({ ok: true, data: { id: "p1" }, origin: "user", requestId: "hdr" });
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("http://api.test/api/projects?x=1");
    expect(init.body).toBe('{"name":"A"}');
    expect(new Headers(init.headers).get("Content-Type")).toBe("application/json");
    expect(new Headers(init.headers).get("Authorization")).toBeNull();
  });

  it("maps a network failure to a retryable UNKNOWN error", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const res = (await apiFetch("/api/projects")) as ApiError;
    expect(res.error).toMatchObject({ code: "UNKNOWN", details: { reason: "network", retryable: true } });
  });

  it("times out long calls", async () => {
    vi.useFakeTimers();
    vi.stubGlobal(
      "fetch",
      vi.fn((_url: string, init: RequestInit) => new Promise((_, reject) => init.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError"))))),
    );
    const pending = apiFetch("/api/slow", { timeoutMs: 1000 });
    await vi.advanceTimersByTimeAsync(1000);
    expect(((await pending) as ApiError).error.details).toMatchObject({ reason: "timeout", retryable: true });
  });

  it("reports a caller abort as not retryable", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn((_url: string, init: RequestInit) => new Promise((_, reject) => init.signal?.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError"))))),
    );
    const controller = new AbortController();
    const pending = apiFetch("/api/x", { signal: controller.signal });
    controller.abort();
    expect(((await pending) as ApiError).error.details).toMatchObject({ reason: "aborted", retryable: false });
  });
});

describe("errors map to ErrorState", () => {
  const err = (code: ApiError["error"]["code"], retryable: boolean): ApiError => ({
    ok: false,
    error: { code, message: "m", details: { retryable } },
    requestId: "req_9",
  });

  it("passes the code and request id, and offers Retry only when it can help", () => {
    const retry = vi.fn();
    expect(errorStateProps(err("UNKNOWN", true), retry)).toEqual({ code: "UNKNOWN", requestId: "req_9", onRetry: retry });
    expect(errorStateProps(err("VALIDATION", false), retry).onRetry).toBeUndefined();
  });

  it("unwrap returns data or throws ApiRequestError with the code", () => {
    expect(unwrap({ ok: true, data: 5, origin: "computed", requestId: "" })).toBe(5);
    try {
      unwrap(err("NOT_FOUND", false));
      expect.unreachable();
    } catch (e) {
      expect(e).toBeInstanceOf(ApiRequestError);
      expect((e as ApiRequestError).code).toBe("NOT_FOUND");
    }
  });
});

describe("apiUpload", () => {
  class FakeXhr {
    static last: FakeXhr;
    upload: { onprogress?: (e: { lengthComputable: boolean; loaded: number; total: number }) => void } = {};
    onload?: () => void;
    onerror?: () => void;
    onabort?: () => void;
    ontimeout?: () => void;
    status = 0;
    responseText = "";
    timeout = 0;
    method = "";
    url = "";
    headers: Record<string, string> = {};
    body: unknown;
    constructor() {
      FakeXhr.last = this;
    }
    open(method: string, url: string) {
      this.method = method;
      this.url = url;
    }
    setRequestHeader(k: string, v: string) {
      this.headers[k] = v;
    }
    getResponseHeader() {
      return "upl_1";
    }
    send(body: unknown) {
      this.body = body;
    }
    abort() {
      this.onabort?.();
    }
  }

  beforeEach(() => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
    vi.stubGlobal("XMLHttpRequest", FakeXhr);
  });

  it("reports progress and parses the envelope", async () => {
    const progress = vi.fn();
    const form = new FormData();
    const pending = apiUpload<{ id: string }>("/api/files", form, { onProgress: progress });
    const xhr = FakeXhr.last;
    xhr.upload.onprogress?.({ lengthComputable: true, loaded: 50, total: 100 });
    xhr.status = 201;
    xhr.responseText = JSON.stringify({ ok: true, data: { id: "f1" }, origin: "user", requestId: "" });
    xhr.onload?.();
    expect(await pending).toEqual({ ok: true, data: { id: "f1" }, origin: "user", requestId: "upl_1" });
    expect(progress.mock.calls.map((c) => c[0])).toEqual([0.5, 1]);
    expect(xhr.method).toBe("POST");
    expect(xhr.body).toBe(form);
  });

  it("maps a dropped connection to a retryable UPLOAD_FAILED", async () => {
    const pending = apiUpload("/api/files", new FormData());
    FakeXhr.last.onerror?.();
    const res = (await pending) as ApiError;
    expect(res.error.code).toBe("UPLOAD_FAILED");
    expect(isRetryable(res)).toBe(true);
  });

  it("cancels through the AbortSignal", async () => {
    const controller = new AbortController();
    const pending = apiUpload("/api/files", new FormData(), { signal: controller.signal });
    controller.abort();
    expect(((await pending) as ApiError).error.details).toMatchObject({ reason: "aborted" });
  });
});
