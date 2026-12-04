/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/lib/api.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.3 API client and data-source switch (P0, 1 h)
 * Priority: P0
 * Scheduled Date: Fri 4 Dec 2026 (Day 4) · includes Friday 4 Dec half day (~4 h at own time, no
 *   meetings)
 * Status: Implemented — WBS 1.3.3 (Fri 4 Dec). Q07 decided: NEXT_PUBLIC_DATA_SOURCE_<MODULE>
 *   (PLATFORM | DISCOVERY | DATA | WMW) overrides NEXT_PUBLIC_DATA_SOURCE; default mock.
 *
 * Purpose: Typed fetch wrapper returning ApiResponse<T>, plus the per-module data-source switch
 *   (NEXT_PUBLIC_DATA_SOURCE=mock|api) so each module flips from mock to API by configuration only.
 *
 * Responsibilities:
 *   - Build request URLs from NEXT_PUBLIC_API_BASE_URL (exact env name decided by M1; document in
 *     .env.example).
 *   - Parse the envelope { ok, data, origin, requestId } or { ok:false, error }.
 *   - Map network failures and non-JSON responses to ApiError UNKNOWN with retry hint.
 *   - Expose dataSource(module) returning "mock" | "api" for discovery, data, wmw and platform.
 *   - Never attach any API key — the browser never sees secrets.
 *
 * Implementation Steps:
 *   1. Define apiFetch<T>(path, init) returning Promise<ApiResponse<T>>.
 *   2. Define multipart upload helper for /api/files and module upload endpoints with progress
 *      callback.
 *   3. Define dataSource(module) reading the NEXT_PUBLIC_DATA_SOURCE value(s).
 *   4. Unit-test envelope parsing and error mapping.
 *
 * Required Technologies:
 *   - TypeScript
 *   - fetch API
 *
 * Expected Interfaces:
 *   - apiFetch<T>(path: string, init?: RequestInit): Promise<ApiResponse<T>>
 *   - apiUpload<T>(path, formData, onProgress?): Promise<ApiResponse<T>>
 *   - dataSource(module: "platform"|"discovery"|"data"|"wmw"): "mock"|"api"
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
 *   - Plan names one variable NEXT_PUBLIC_DATA_SOURCE "per module" without exact per-module names
 *     — see docs/open-questions.md.
 *   - 204/empty bodies, timeouts on long AI calls, CORS errors.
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

import type { ApiError, ApiResponse, ErrorCode } from "@/contracts/common";

// ── Data-source switch (Q07) ──────────────────────────────────────────────────

export type DataModule = "platform" | "discovery" | "data" | "wmw";
export type DataSource = "mock" | "api";

function parseSource(value: string | undefined): DataSource | undefined {
  const v = value?.trim().toLowerCase();
  return v === "api" || v === "mock" ? v : undefined;
}

/** Next.js only inlines `NEXT_PUBLIC_*` for literal `process.env.NAME` reads, so each name is spelled out. */
function moduleSetting(module: DataModule): string | undefined {
  switch (module) {
    case "platform":
      return process.env.NEXT_PUBLIC_DATA_SOURCE_PLATFORM;
    case "discovery":
      return process.env.NEXT_PUBLIC_DATA_SOURCE_DISCOVERY;
    case "data":
      return process.env.NEXT_PUBLIC_DATA_SOURCE_DATA;
    case "wmw":
      return process.env.NEXT_PUBLIC_DATA_SOURCE_WMW;
  }
}

/**
 * Where a module reads its data: `NEXT_PUBLIC_DATA_SOURCE_<MODULE>`, else `NEXT_PUBLIC_DATA_SOURCE`,
 * else "mock". Unknown values are ignored, so a typo never silently switches a module to the API.
 */
export function dataSource(module: DataModule): DataSource {
  return parseSource(moduleSetting(module)) ?? parseSource(process.env.NEXT_PUBLIC_DATA_SOURCE) ?? "mock";
}

// ── URLs ──────────────────────────────────────────────────────────────────────

export type QueryValue = string | number | boolean | null | undefined;
export type Query = Record<string, QueryValue>;

/** `NEXT_PUBLIC_API_BASE_URL` without a trailing slash; empty means same origin (behind Caddy). */
export function apiBaseUrl(): string {
  return (process.env.NEXT_PUBLIC_API_BASE_URL ?? "").trim().replace(/\/+$/, "");
}

/** Absolute URL for an API path (`/api/...`). Null/undefined query values are left out. */
export function apiUrl(path: string, query?: Query): string {
  const url = /^https?:\/\//i.test(path) ? path : `${apiBaseUrl()}${path.startsWith("/") ? "" : "/"}${path}`;
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== null && value !== undefined) params.append(key, String(value));
  }
  const qs = params.toString();
  return qs ? `${url}${url.includes("?") ? "&" : "?"}${qs}` : url;
}

// ── Envelope parsing and error mapping ────────────────────────────────────────

/** Why a request failed on the client side; kept in `error.details.reason`. */
export type FailureReason = "network" | "timeout" | "aborted" | "http" | "invalid_response";

export interface ClientErrorDetails extends Record<string, unknown> {
  reason: FailureReason;
  status?: number;
  /** True when trying again can help (network, timeout, 408/429/5xx). Drives ErrorState's Retry. */
  retryable: boolean;
}

const REQUEST_ID_HEADER = "X-Request-ID";
export const DEFAULT_TIMEOUT_MS = 30_000;

function failure(code: ErrorCode, message: string, details: ClientErrorDetails, requestId = ""): ApiError {
  return { ok: false, error: { code, message, details }, requestId };
}

function codeForStatus(status: number): ErrorCode {
  if (status === 400 || status === 422) return "VALIDATION";
  if (status === 404) return "NOT_FOUND";
  if (status === 413) return "FILE_TOO_LARGE";
  if (status === 415) return "UNSUPPORTED_FILE";
  return "UNKNOWN";
}

function retryableStatus(status: number): boolean {
  return status === 408 || status === 429 || status >= 500;
}

function isEnvelope(value: unknown): value is ApiResponse<unknown> {
  if (typeof value !== "object" || value === null) return false;
  const v = value as Record<string, unknown>;
  if (v.ok === true) return "data" in v;
  if (v.ok === false) {
    const e = v.error as Record<string, unknown> | undefined;
    return typeof e === "object" && e !== null && typeof e.code === "string";
  }
  return false;
}

/** Turns a raw HTTP result into an ApiResponse. Shared by apiFetch (fetch) and apiUpload (XHR). */
export function parseApiResponse<T>(status: number, text: string, requestIdHeader?: string | null): ApiResponse<T> {
  const rid = requestIdHeader ?? "";
  const ok = status >= 200 && status < 300;
  if (!text.trim()) {
    if (ok) return { ok: true, data: undefined as T, origin: "computed", requestId: rid };
    return failure(codeForStatus(status), `Request failed (${status})`, { reason: "http", status, retryable: retryableStatus(status) }, rid);
  }
  let body: unknown;
  try {
    body = JSON.parse(text);
  } catch {
    body = undefined;
  }
  if (isEnvelope(body)) {
    const requestId = body.requestId || rid;
    if (body.ok && !ok) {
      // Success envelope on an error status: trust the status.
      return failure(codeForStatus(status), `Request failed (${status})`, { reason: "http", status, retryable: retryableStatus(status) }, requestId);
    }
    if (!body.ok) {
      const details = { ...(body.error.details ?? {}), status, retryable: retryableStatus(status) };
      return { ...body, error: { ...body.error, details }, requestId };
    }
    return { ...(body as ApiResponse<T>), requestId };
  }
  if (ok) {
    return failure("UNKNOWN", "The server sent an unexpected response.", { reason: "invalid_response", status, retryable: true }, rid);
  }
  return failure(codeForStatus(status), `Request failed (${status})`, { reason: "http", status, retryable: retryableStatus(status) }, rid);
}

/** Whether "Try again" makes sense for this error. */
export function isRetryable(error: ApiError): boolean {
  return error.error.details?.retryable === true;
}

/**
 * Props for `<ErrorState>` from an ApiError: the code picks the translated message, the requestId
 * is shown small for support, and Retry is offered only when it can help.
 */
export function errorStateProps(error: ApiError, retry?: () => void): { code: ErrorCode; requestId?: string; onRetry?: () => void } {
  return {
    code: error.error.code,
    requestId: error.requestId || undefined,
    onRetry: retry && isRetryable(error) ? retry : undefined,
  };
}

/** Thrown by `unwrap` for code that prefers exceptions (e.g. TanStack Query). */
export class ApiRequestError extends Error {
  readonly response: ApiError;
  constructor(response: ApiError) {
    super(response.error.message);
    this.name = "ApiRequestError";
    this.response = response;
  }
  get code(): ErrorCode {
    return this.response.error.code;
  }
}

/** Returns `data` or throws ApiRequestError. */
export function unwrap<T>(response: ApiResponse<T>): T {
  if (!response.ok) throw new ApiRequestError(response);
  return response.data;
}

// ── apiFetch ──────────────────────────────────────────────────────────────────

export interface ApiRequestInit extends Omit<RequestInit, "body"> {
  body?: BodyInit | null;
  /** Sent as JSON with `Content-Type: application/json`. */
  json?: unknown;
  query?: Query;
  /** Default 30 s; pass a longer value for AI calls, or 0 for none. */
  timeoutMs?: number;
}

/**
 * Typed fetch wrapper. Never throws: network failures, timeouts, aborts and non-JSON answers become
 * an ApiError (code UNKNOWN with `details.reason`), so pages can always render `<ErrorState>`.
 * The browser never sends an API key; secrets stay on the server.
 */
export async function apiFetch<T>(path: string, init: ApiRequestInit = {}): Promise<ApiResponse<T>> {
  const { json, query, timeoutMs = DEFAULT_TIMEOUT_MS, headers, signal, body: rawBody, ...rest } = init;
  const h = new Headers(headers);
  if (!h.has("Accept")) h.set("Accept", "application/json");
  let body = rawBody;
  if (json !== undefined) {
    body = JSON.stringify(json);
    if (!h.has("Content-Type")) h.set("Content-Type", "application/json");
  } else if (typeof body === "string" && !h.has("Content-Type")) {
    h.set("Content-Type", "application/json");
  }

  const controller = new AbortController();
  let timedOut = false;
  const timer = timeoutMs > 0 ? setTimeout(() => ((timedOut = true), controller.abort()), timeoutMs) : undefined;
  const forwardAbort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  else signal?.addEventListener("abort", forwardAbort, { once: true });

  try {
    const response = await fetch(apiUrl(path, query), { ...rest, body, headers: h, signal: controller.signal });
    const text = await response.text();
    return parseApiResponse<T>(response.status, text, response.headers.get(REQUEST_ID_HEADER));
  } catch {
    if (timedOut) return failure("UNKNOWN", "The server took too long to answer.", { reason: "timeout", retryable: true });
    if (signal?.aborted) return failure("UNKNOWN", "The request was cancelled.", { reason: "aborted", retryable: false });
    return failure("UNKNOWN", "Could not reach the server.", { reason: "network", retryable: true });
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", forwardAbort);
  }
}

// ── apiUpload ─────────────────────────────────────────────────────────────────

export interface ApiUploadOptions {
  /** Called with 0..1 while the body is sent, and 1 when the server answered. */
  onProgress?: (fraction: number) => void;
  signal?: AbortSignal;
  query?: Query;
  method?: "POST" | "PUT";
  /** Default none: large videos can take minutes. */
  timeoutMs?: number;
}

/**
 * Multipart upload with progress (fetch cannot report upload progress, so this uses XHR).
 * Same envelope and error mapping as apiFetch; never throws.
 */
export function apiUpload<T>(path: string, formData: FormData, options: ApiUploadOptions = {}): Promise<ApiResponse<T>> {
  const { onProgress, signal, query, method = "POST", timeoutMs = 0 } = options;
  return new Promise((resolve) => {
    if (signal?.aborted) {
      resolve(failure("UNKNOWN", "The request was cancelled.", { reason: "aborted", retryable: false }));
      return;
    }
    const xhr = new XMLHttpRequest();
    const onAbortSignal = () => xhr.abort();
    const done = (result: ApiResponse<T>) => {
      signal?.removeEventListener("abort", onAbortSignal);
      resolve(result);
    };
    xhr.open(method, apiUrl(path, query));
    xhr.setRequestHeader("Accept", "application/json");
    xhr.timeout = timeoutMs;
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable && e.total > 0) onProgress?.(Math.min(1, e.loaded / e.total));
    };
    xhr.onload = () => {
      onProgress?.(1);
      done(parseApiResponse<T>(xhr.status, xhr.responseText ?? "", xhr.getResponseHeader(REQUEST_ID_HEADER)));
    };
    xhr.onerror = () => done(failure("UPLOAD_FAILED", "The upload could not reach the server.", { reason: "network", retryable: true }));
    xhr.ontimeout = () => done(failure("UPLOAD_FAILED", "The upload took too long.", { reason: "timeout", retryable: true }));
    xhr.onabort = () => done(failure("UNKNOWN", "The upload was cancelled.", { reason: "aborted", retryable: false }));
    signal?.addEventListener("abort", onAbortSignal, { once: true });
    xhr.send(formData);
  });
}
