/**
 * Watch Me Work API implementation (WBS 4.1.2). Owner: Member 4.
 *
 * Calls /api/workflows/* and /api/scripts/{id}/test on the FastAPI backend. Uses a local
 * fetch helper with the same signature as M1's planned `apiFetch` (lib/api.ts); switch the
 * import when shared release 0.1 lands.
 */
import type { ApiResponse, ID } from '@/contracts/common';
import type {
  AutomationOpportunity,
  AutomationScript,
  AutomationTestResult,
  Workflow,
  WorkflowInput,
} from '@/contracts/watch-me-work';

type WorkflowStatus = Workflow['status'];
import type { AnalysisResult, NewWorkflow, WmwService, WorkflowPatch } from './wmw.service';

const BASE = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8004';

export async function apiFetch<T>(path: string, init?: RequestInit): Promise<ApiResponse<T>> {
  try {
    const res = await fetch(`${BASE}${path}`, {
      ...init,
      headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    });
    const body = (await res.json()) as ApiResponse<T>;
    if (typeof body === 'object' && body !== null && 'ok' in body) return body;
    throw new Error('Unexpected response shape');
  } catch {
    return {
      ok: false,
      error: { code: 'UNKNOWN', message: 'The server could not be reached.' },
      requestId: 'client',
    };
  }
}

const json = (body: unknown): RequestInit => ({ body: JSON.stringify(body) });

export const wmwApiService: WmwService = {
  listWorkflows: (status?: WorkflowStatus) =>
    apiFetch<Workflow[]>(`/api/workflows${status ? `?status=${encodeURIComponent(status)}` : ''}`),
  getWorkflow: (id: ID) => apiFetch<Workflow>(`/api/workflows/${encodeURIComponent(id)}`),
  createWorkflow: (input: NewWorkflow) => apiFetch<Workflow>('/api/workflows', { method: 'POST', ...json(input) }),
  updateWorkflow: (id: ID, patch: WorkflowPatch) =>
    apiFetch<Workflow>(`/api/workflows/${encodeURIComponent(id)}`, { method: 'PATCH', ...json(patch) }),
  saveInputs: (input: WorkflowInput) =>
    apiFetch<WorkflowInput>(`/api/workflows/${encodeURIComponent(input.workflowId)}/inputs`, {
      method: 'POST',
      ...json(input),
    }),
  analyze: (id: ID) => apiFetch<AnalysisResult>(`/api/workflows/${encodeURIComponent(id)}/analyze`, { method: 'POST' }),
  getOpportunities: (id: ID) =>
    apiFetch<AutomationOpportunity[]>(`/api/workflows/${encodeURIComponent(id)}/opportunities`),
  generateScript: (id: ID) =>
    apiFetch<AutomationScript>(`/api/workflows/${encodeURIComponent(id)}/script`, { method: 'POST' }),
  testScript: (scriptId: ID) =>
    apiFetch<AutomationTestResult>(`/api/scripts/${encodeURIComponent(scriptId)}/test`, { method: 'POST' }),
};
