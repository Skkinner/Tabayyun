import type { ApiResponse, Locale } from '@/contracts/common';
import type { ProblemStatement } from '@/contracts/discovery';
import type { DiagnosticReport, FeasibilityResult } from '@/contracts/feasibility';
import type {
  FeasibilityOptions,
  InterviewRequest,
  InterviewState,
  InterviewTurnResult,
  ProblemPatch,
  ProblemVersion,
  ReportEvidence,
} from '../types';
import type { DiscoveryService } from './discovery.service';

export function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';
}

function clientError<T>(message: string, details: Record<string, unknown>): ApiResponse<T> {
  return { ok: false, error: { code: 'UNKNOWN', message, details: { retry: true, ...details } }, requestId: 'client' };
}

export const TIMEOUT_MS = {
  standard: 30_000,
  interview: 120_000,
  report: 300_000,
  feasibility: 600_000,
};

export async function apiFetch<T>(path: string, init?: RequestInit, timeoutMs: number = TIMEOUT_MS.standard): Promise<ApiResponse<T>> {
  const controller = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, timeoutMs);
  let response: Response;
  let body: unknown = null;
  try {
    try {
      response = await fetch(apiBaseUrl() + path, {
        ...init,
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
      });
    } catch {
      if (timedOut) return clientError<T>('Request timed out', { timeout: true });
      return clientError<T>('Network error', { network: true });
    }
    try {
      body = await response.json();
    } catch {
      if (timedOut) return clientError<T>('Request timed out', { timeout: true });
      body = null;
    }
  } finally {
    clearTimeout(timer);
  }
  if (!body || typeof body !== 'object' || !('ok' in body)) {
    return clientError<T>(`Unexpected response (${response.status})`, { status: response.status });
  }
  return body as ApiResponse<T>;
}

export function feasibilityQuery(options: FeasibilityOptions): string {
  const params = new URLSearchParams();
  if (options.scenario) params.set('scenario', options.scenario);
  if (options.locale) params.set('locale', options.locale);
  if (options.refresh) params.set('refresh', 'true');
  const text = params.toString();
  return text ? `?${text}` : '';
}

function path(projectId: string, rest: string): string {
  return `/api/projects/${encodeURIComponent(projectId)}${rest}`;
}

export const apiDiscoveryService: DiscoveryService = {
  getInterview: (projectId) => apiFetch<InterviewState>(path(projectId, '/interview')),
  sendInterview: (projectId, body: InterviewRequest) =>
    apiFetch<InterviewTurnResult>(
      path(projectId, '/interview/messages'),
      { method: 'POST', body: JSON.stringify(body) },
      TIMEOUT_MS.interview,
    ),
  getProblem: (projectId) => apiFetch<ProblemStatement>(path(projectId, '/problem')),
  updateProblem: (projectId, patch: ProblemPatch) =>
    apiFetch<ProblemStatement>(path(projectId, '/problem'), { method: 'PUT', body: JSON.stringify(patch) }),
  approveProblem: (projectId) => apiFetch<ProblemStatement>(path(projectId, '/problem/approve'), { method: 'POST' }),
  getProblemVersions: (projectId) => apiFetch<ProblemVersion[]>(path(projectId, '/problem/versions')),
  getFeasibility: (projectId, options: FeasibilityOptions = {}) =>
    apiFetch<FeasibilityResult>(path(projectId, `/feasibility${feasibilityQuery(options)}`), undefined, TIMEOUT_MS.feasibility),
  getReport: (projectId, locale: Locale) => apiFetch<DiagnosticReport>(path(projectId, `/report?locale=${locale}`)),
  getReportEvidence: (projectId, locale: Locale) =>
    apiFetch<ReportEvidence>(path(projectId, `/report/evidence?locale=${locale}`)),
  generateReport: (projectId, locale: Locale) =>
    apiFetch<DiagnosticReport>(path(projectId, `/report?locale=${locale}`), { method: 'POST' }, TIMEOUT_MS.report),
  approveReport: (projectId, locale: Locale) =>
    apiFetch<DiagnosticReport>(path(projectId, `/report/approve?locale=${locale}`), { method: 'POST' }),
};
