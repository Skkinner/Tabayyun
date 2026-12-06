/**
 * Watch Me Work service interface + factory (WBS 4.1.2). Owner: Member 4.
 *
 * Pages and hooks call `getWmwService()`; it returns the mock or the API implementation
 * based on the data-source switch. Both return the same ApiResponse<T> envelope, and mock
 * results carry origin "simulated".
 *
 * The switch is the shared `dataSource("wmw")` (lib/api.ts): NEXT_PUBLIC_DATA_SOURCE_WMW, else
 * NEXT_PUBLIC_DATA_SOURCE, else mock.
 */
import type { ApiResponse, ID } from '@/contracts/common';
import type {
  AutomationOpportunity,
  AutomationScript,
  AutomationTestResult,
  Workflow,
  WorkflowInput,
} from '@/contracts/watch-me-work';
import { dataSource, type DataSource } from '@/lib/api';
import type { InputDraft } from './inputDraft';

export type WorkflowStatus = Workflow['status'];
export type WorkflowCategory = Workflow['category'];

export interface NewWorkflow {
  name: string;
  category: WorkflowCategory;
  applications: string[];
  frequency: { perDay: number; workingDaysPerWeek: number };
  expectedOutcome?: string;
}

export interface WorkflowPatch {
  name?: string;
  category?: WorkflowCategory;
  applications?: string[];
  frequency?: { perDay: number; workingDaysPerWeek: number };
  steps?: Workflow['steps'];
  status?: WorkflowStatus;
}

/** Response of POST /api/workflows/{id}/analyze (AnalysisResult in wmw/schemas.py). */
export interface AnalysisResult {
  workflowId: ID;
  combination: 'C1' | 'C2' | 'C3' | 'C4' | 'C5' | 'C6' | 'C7';
  status: 'analyzed' | 'needs_info';
  steps: Workflow['steps'];
  clarificationQuestions: string[];
  conflicts: { field: string; textValue: number; observedValue: number; message: string }[];
  repetitions: { id: string; loopLength: number; repeatCount: number; stepIds: ID[]; secondsPerRepetition?: number }[];
  promptVersion: string;
  origin: 'simulated' | 'computed' | 'user' | 'ai';
}

/** GET /api/workflows/{id}/lab (LabState in wmw/services/lab.py). */
export interface LabSamples {
  source: 'uploaded' | 'demo' | 'none';
  inputs: string[];
  expected?: string | null;
}
export interface ApprovalRecord {
  id: ID;
  scriptId: ID;
  decision: 'approved' | 'rejected';
  note?: string | null;
  decidedAt: string;
}
export interface LabState {
  script?: AutomationScript | null;
  lastRun?: AutomationTestResult | null;
  samples: LabSamples;
  history: ApprovalRecord[];
  /** Set when the script was written before the inputs changed or the workflow was re-analysed. */
  stale?: LabStale | null;
}

export type LabStale = 'inputs_changed' | 'reanalyzed';

/** One key moment of the recording, in seconds from its start. */
export interface Keyframe {
  index: number;
  startSec: number;
  endSec: number;
}

export interface WmwService {
  listWorkflows(status?: WorkflowStatus): Promise<ApiResponse<Workflow[]>>;
  getWorkflow(id: ID): Promise<ApiResponse<Workflow>>;
  createWorkflow(input: NewWorkflow): Promise<ApiResponse<Workflow>>;
  updateWorkflow(id: ID, patch: WorkflowPatch): Promise<ApiResponse<Workflow>>;
  /** Metadata only (JSON). Kept for fixtures and tests; the studio uses uploadInputs. */
  saveInputs(input: WorkflowInput): Promise<ApiResponse<WorkflowInput>>;
  /** Multipart upload of the studio draft: new files + meta (WBS 4.3.1 / 4.3.2). */
  /** `onProgress` gets 0..1 while the files are sent (API mode). */
  uploadInputs(workflowId: ID, draft: InputDraft, onProgress?: (fraction: number) => void): Promise<ApiResponse<WorkflowInput>>;
  /** Saved inputs; NOT_FOUND when nothing was saved yet. */
  getInputs(workflowId: ID): Promise<ApiResponse<WorkflowInput>>;
  analyze(id: ID): Promise<ApiResponse<AnalysisResult>>;
  /** Latest analysis (steps include the user's edits); NOT_FOUND before the first run. */
  getAnalysis(id: ID): Promise<ApiResponse<AnalysisResult>>;
  /** Image URL of an uploaded screenshot, or null when it cannot be shown (mock fixtures). */
  screenshotUrl(workflowId: ID, screenshotId: ID): string | null;
  /** Key moments of the recording, kept as thumbnails after it is deleted (WBS 4.4.3). */
  getKeyframes(workflowId: ID): Promise<ApiResponse<Keyframe[]>>;
  /** Thumbnail URL of one keyframe, or null when there is no image (mock fixtures). */
  keyframeUrl(workflowId: ID, index: number): string | null;
  getOpportunities(id: ID): Promise<ApiResponse<AutomationOpportunity[]>>;
  generateScript(id: ID): Promise<ApiResponse<AutomationScript>>;
  testScript(scriptId: ID): Promise<ApiResponse<AutomationTestResult>>;
  /** pyautogui script for desktop-only apps: download only, never run by Tali'a (WBS 4.6.5). */
  generateDesktopScript(id: ID): Promise<ApiResponse<AutomationScript>>;
  /** Latest script, its last run, the sample files and past decisions. */
  getLab(workflowId: ID): Promise<ApiResponse<LabState>>;
  getScript(scriptId: ID): Promise<ApiResponse<AutomationScript>>;
  /** Approve (needs a passed run on this exact version) or reject. */
  decideScript(scriptId: ID, decision: ApprovalRecord['decision'], note?: string): Promise<ApiResponse<ApprovalRecord>>;
}

export type { DataSource };

export function wmwDataSource(): DataSource {
  return dataSource('wmw');
}

let cached: { source: DataSource; service: WmwService } | null = null;

export async function getWmwService(): Promise<WmwService> {
  const source = wmwDataSource();
  if (cached?.source === source) return cached.service;
  const service =
    source === 'api'
      ? (await import('./wmw.api')).wmwApiService
      : (await import('./wmw.mock')).wmwMockService;
  cached = { source, service };
  return service;
}
