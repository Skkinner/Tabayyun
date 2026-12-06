// Test helper (not a test file): a tiny in-memory stand-in for the FastAPI routes the dashboard
// and /projects call, mounted on fetch. It answers with the same envelopes and status codes as
// apps/api (projects router, approvals router, events router), so the pages run their real API
// code path: apiFetch → URL/method/body → envelope parsing → hook state → UI.

import { vi } from "vitest";
import type { AgentEvent, HumanApprovalRequest, ModuleSummary } from "@/contracts/agents";
import type { Project } from "@/contracts/project";

export interface FakeApiCall {
  method: string;
  path: string;
  query: URLSearchParams;
  body?: unknown;
}

export interface FakeApiOptions {
  projects?: Project[];
  approvals?: HumanApprovalRequest[];
  events?: AgentEvent[];
  /** Summaries by module; a module left out answers 404 (endpoint not live yet). */
  summaries?: Partial<Record<ModuleSummary["module"], ModuleSummary>>;
  /** Return a Response (or throw) to override any route, e.g. to simulate failures. */
  intercept?: (call: FakeApiCall) => Response | undefined;
}

let rid = 0;
const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", "X-Request-ID": `req-${++rid}` } });
const ok = (data: unknown, status = 200) => json(status, { ok: true, data, origin: "user", requestId: `req-${rid + 1}` });
const notFound = (what: string) =>
  json(404, { ok: false, error: { code: "NOT_FOUND", message: `${what} not found` }, requestId: `req-${rid + 1}` });

export function installFakeApi(options: FakeApiOptions = {}) {
  const projects = new Map((options.projects ?? []).map((p) => [p.id, structuredClone(p)]));
  const before = new Map<string, Project["status"]>();
  const calls: FakeApiCall[] = [];
  let tick = Date.parse("2026-12-05T12:00:00Z");
  const touch = (p: Project) => {
    tick += 1000;
    p.updatedAt = new Date(tick).toISOString();
  };

  const fetchMock = vi.fn(async (input: RequestInfo | URL, init: RequestInit = {}) => {
    const url = new URL(String(input), "http://api.test");
    const method = (init.method ?? "GET").toUpperCase();
    const body = typeof init.body === "string" ? JSON.parse(init.body) : undefined;
    const call: FakeApiCall = { method, path: url.pathname, query: url.searchParams, body };
    calls.push(call);

    const overridden = options.intercept?.(call);
    if (overridden) return overridden;

    const path = url.pathname;
    if (path === "/api/projects" && method === "GET") {
      const all = [...projects.values()]
        .filter((p) => url.searchParams.get("includeArchived") === "true" || p.status !== "archived")
        .sort((a, b) => Date.parse(b.updatedAt) - Date.parse(a.updatedAt));
      return ok(all);
    }
    const m = path.match(/^\/api\/projects\/([^/]+)(?:\/(archive|restore))?$/);
    if (m) {
      const p = projects.get(decodeURIComponent(m[1]));
      if (!p) return notFound("Project");
      if (m[2] === "archive" && method === "POST") {
        if (p.status !== "archived") {
          before.set(p.id, p.status);
          p.status = "archived";
          touch(p);
        }
        return ok(p);
      }
      if (m[2] === "restore" && method === "POST") {
        if (p.status === "archived") {
          p.status = before.get(p.id) ?? "draft";
          touch(p);
        }
        return ok(p);
      }
      if (method === "GET") return ok(p);
      if (method === "PATCH") {
        Object.assign(p, body);
        touch(p);
        return ok(p);
      }
      if (method === "DELETE") {
        projects.delete(p.id);
        return ok(p);
      }
    }
    if (path === "/api/approvals" && method === "GET") {
      const status = url.searchParams.get("status");
      return ok((options.approvals ?? []).filter((a) => !status || a.status === status));
    }
    if (path === "/api/events" && method === "GET") return ok(options.events ?? []);
    const s = path.match(/^\/api\/(discovery|data|wmw)\/summary$/);
    if (s) {
      const summary = options.summaries?.[s[1] as ModuleSummary["module"]];
      return summary ? ok(summary) : notFound("Route");
    }
    return notFound("Route");
  });

  vi.stubGlobal("fetch", fetchMock);
  return {
    fetch: fetchMock,
    calls,
    /** What the "database" holds now (ignores archive filtering). */
    stored: () => [...projects.values()],
    find: (method: string, path: string) => calls.filter((c) => c.method === method && c.path === path),
  };
}

/** jsdom has no EventSource; this one stays open and silent (live events are covered in sse-client tests). */
export class SilentEventSource {
  static readonly CONNECTING = 0;
  static readonly OPEN = 1;
  static readonly CLOSED = 2;
  static instances: SilentEventSource[] = [];
  readyState = 1;
  onopen: (() => void) | null = null;
  onmessage: ((e: MessageEvent<string>) => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(public url: string) {
    SilentEventSource.instances.push(this);
    queueMicrotask(() => this.onopen?.());
  }
  close() {
    this.readyState = 2;
  }
}

/** Point every module at the given source (the per-module switch wins over the global one). */
export function setDataSources(env: { platform: "mock" | "api"; discovery?: "mock" | "api"; data?: "mock" | "api"; wmw?: "mock" | "api" }) {
  vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://api.test");
  vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE", "mock");
  vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_PLATFORM", env.platform);
  vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_DISCOVERY", env.discovery ?? env.platform);
  vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_DATA", env.data ?? env.platform);
  vi.stubEnv("NEXT_PUBLIC_DATA_SOURCE_WMW", env.wmw ?? env.platform);
}
