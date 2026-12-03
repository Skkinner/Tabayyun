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
} from '../types';
import type { DiscoveryService } from './discovery.service';

export function apiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? 'http://localhost:8000';
}

function clientError<T>(message: string, details: Record<string, unknown>): ApiResponse<T> {
  return { ok: false, error: { code: 'UNKNOWN', message, details: { retry: true, ...details } }, requestId: 'client' };
}

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<ApiResponse<T>> {
  let response: Response;
  try {
    response = await fetch(apiBaseUrl() + path, {
      ...init,
      headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    });
  } catch {
    return clientError<T>('Network error', { network: true });
  }
  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    body = null;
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
    apiFetch<InterviewTurnResult>(path(projectId, '/interview/messages'), { method: 'POST', body: JSON.stringify(body) }),
  getProblem: (projectId) => apiFetch<ProblemStatement>(path(projectId, '/problem')),
  updateProblem: (projectId, patch: ProblemPatch) =>
    apiFetch<ProblemStatement>(path(projectId, '/problem'), { method: 'PUT', body: JSON.stringify(patch) }),
  approveProblem: (projectId) => apiFetch<ProblemStatement>(path(projectId, '/problem/approve'), { method: 'POST' }),
  getProblemVersions: (projectId) => apiFetch<ProblemVersion[]>(path(projectId, '/problem/versions')),
  getFeasibility: (projectId, options: FeasibilityOptions = {}) =>
    apiFetch<FeasibilityResult>(path(projectId, `/feasibility${feasibilityQuery(options)}`)),
  getReport: (projectId, locale: Locale) => apiFetch<DiagnosticReport>(path(projectId, `/report?locale=${locale}`)),
};
