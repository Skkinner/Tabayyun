/**
 * Watch Me Work API implementation (WBS 4.1.2). Owner: Member 4.
 *
 * Calls /api/workflows/* and /api/scripts/* on the FastAPI backend through the shared client
 * (lib/api.ts, WBS 1.3.3): base URL from NEXT_PUBLIC_API_BASE_URL, envelope parsing, timeouts
 * and upload progress. Model-backed calls get a longer timeout than the 30 s default.
 */
import type { ID } from '@/contracts/common';
import { apiFetch, apiUpload, apiUrl } from '@/lib/api';
import type {
  AutomationOpportunity,
  AutomationScript,
  AutomationTestResult,
  Workflow,
  WorkflowInput,
} from '@/contracts/watch-me-work';

type WorkflowStatus = Workflow['status'];
import type { AnalysisResult, ApprovalRecord, Keyframe, LabState, NewWorkflow, WmwService, WorkflowPatch } from './wmw.service';
import { filesToUpload, toUploadMeta, type InputDraft } from './inputDraft';

/** Analysis, script writing and sandbox runs call a model or Docker: allow up to 3 minutes. */
const SLOW = { timeoutMs: 180_000 };

export const wmwApiService: WmwService = {
  listWorkflows: (status?: WorkflowStatus) =>
    apiFetch<Workflow[]>('/api/workflows', { query: { status } }),
  getWorkflow: (id: ID) => apiFetch<Workflow>(`/api/workflows/${encodeURIComponent(id)}`),
  createWorkflow: (input: NewWorkflow) => apiFetch<Workflow>('/api/workflows', { method: 'POST', json: input }),
  updateWorkflow: (id: ID, patch: WorkflowPatch) =>
    apiFetch<Workflow>(`/api/workflows/${encodeURIComponent(id)}`, { method: 'PATCH', json: patch }),
  saveInputs: (input: WorkflowInput) =>
    apiFetch<WorkflowInput>(`/api/workflows/${encodeURIComponent(input.workflowId)}/inputs`, {
      method: 'POST',
      json: input,
    }),
  uploadInputs: (workflowId: ID, draft: InputDraft, onProgress?: (fraction: number) => void) => {
    const form = new FormData();
    form.append('meta', JSON.stringify(toUploadMeta(draft)));
    const files = filesToUpload(draft);
    for (const f of files.screenshots) form.append('screenshots', f, f.name);
    if (files.video) form.append('video', files.video, files.video.name);
    for (const f of files.supporting) form.append('supportingFiles', f, f.name);
    return apiUpload<WorkflowInput>(`/api/workflows/${encodeURIComponent(workflowId)}/inputs`, form, { onProgress });
  },
  getInputs: (workflowId: ID) => apiFetch<WorkflowInput>(`/api/workflows/${encodeURIComponent(workflowId)}/inputs`),
  analyze: (id: ID) => apiFetch<AnalysisResult>(`/api/workflows/${encodeURIComponent(id)}/analyze`, { method: 'POST', ...SLOW }),
  getAnalysis: (id: ID) => apiFetch<AnalysisResult>(`/api/workflows/${encodeURIComponent(id)}/analysis`),
  screenshotUrl: (workflowId: ID, screenshotId: ID) =>
    apiUrl(`/api/workflows/${encodeURIComponent(workflowId)}/screenshots/${encodeURIComponent(screenshotId)}`),
  getKeyframes: (workflowId: ID) => apiFetch<Keyframe[]>(`/api/workflows/${encodeURIComponent(workflowId)}/keyframes`),
  keyframeUrl: (workflowId: ID, index: number) =>
    apiUrl(`/api/workflows/${encodeURIComponent(workflowId)}/keyframes/${index}`),
  getOpportunities: (id: ID) =>
    apiFetch<AutomationOpportunity[]>(`/api/workflows/${encodeURIComponent(id)}/opportunities`, SLOW),
  generateScript: (id: ID) =>
    apiFetch<AutomationScript>(`/api/workflows/${encodeURIComponent(id)}/script`, { method: 'POST', ...SLOW }),
  generateDesktopScript: (id: ID) =>
    apiFetch<AutomationScript>(`/api/workflows/${encodeURIComponent(id)}/desktop-script`, { method: 'POST', ...SLOW }),
  testScript: (scriptId: ID) =>
    apiFetch<AutomationTestResult>(`/api/scripts/${encodeURIComponent(scriptId)}/test`, { method: 'POST', ...SLOW }),
  getLab: (workflowId: ID) => apiFetch<LabState>(`/api/workflows/${encodeURIComponent(workflowId)}/lab`),
  getScript: (scriptId: ID) => apiFetch<AutomationScript>(`/api/scripts/${encodeURIComponent(scriptId)}`),
  decideScript: (scriptId: ID, decision: ApprovalRecord['decision'], note?: string) =>
    apiFetch<ApprovalRecord>(`/api/scripts/${encodeURIComponent(scriptId)}/decision`, {
      method: 'POST',
      json: { decision, note: note?.trim() || undefined },
    }),
};
