/**
 * Watch Me Work mock implementation (WBS 4.1.1). Owner: Member 4.
 *
 * Returns the Demo B fixtures from ../mocks (byte-identical to the backend fixtures; see
 * apps/api/app/modules/wmw/fixtures/build_fixtures.py). State lives in memory for the
 * session. The analysis fixture is chosen from the saved input combination (C1–C7, or
 * insufficient for one screenshot alone). Test runs: run 1 fails, run 2 passes.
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
import analysisAll from '../mocks/analysis.all.json';
import analysisInsufficient from '../mocks/analysis.insufficient.json';
import analysisScreens from '../mocks/analysis.screens.json';
import analysisScreensVideo from '../mocks/analysis.screens-video.json';
import analysisText from '../mocks/analysis.text.json';
import analysisTextScreens from '../mocks/analysis.text-screens.json';
import analysisTextVideo from '../mocks/analysis.text-video.json';
import analysisVideo from '../mocks/analysis.video.json';
import opportunityFixture from '../mocks/opportunity.demo_b.json';
import scriptFixture from '../mocks/script.demo_b.json';
import runFailed from '../mocks/test-run.failed.json';
import runPassed from '../mocks/test-run.passed.json';
import workflowsFixture from '../mocks/workflows.json';
import { computeSavings, MIN_TEXT_CHARS } from './savings';
import type { AnalysisResult, NewWorkflow, WmwService, WorkflowPatch } from './wmw.service';
import { analyzeBlockers, toWorkflowInput, type InputDraft } from './inputDraft';

const ANALYSIS: Record<string, unknown> = {
  text: analysisText,
  screenshots: analysisScreens,
  video: analysisVideo,
  'screenshots+text': analysisTextScreens,
  'text+video': analysisTextVideo,
  'screenshots+video': analysisScreensVideo,
  'screenshots+text+video': analysisAll,
};

const clone = <T>(x: T): T => JSON.parse(JSON.stringify(x)) as T;
const now = () => new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');
const rid = () => `req_mock_${Math.random().toString(36).slice(2, 8)}`;
const ok = <T>(data: T): ApiResponse<T> => ({ ok: true, data, origin: 'simulated', requestId: rid() });
const fail = <T>(code: 'NOT_FOUND' | 'INSUFFICIENT_DATA' | 'VALIDATION', message: string): ApiResponse<T> => ({
  ok: false,
  error: { code, message },
  requestId: rid(),
});
/** Small delay so loading states are visible in mock mode. */
const later = <T>(value: T, ms = 250) => new Promise<T>((r) => setTimeout(() => r(value), ms));

let workflows: Workflow[] = clone(workflowsFixture as Workflow[]);
const inputs = new Map<ID, WorkflowInput>();
const runs = new Map<ID, number>();
const analyses = new Map<ID, AnalysisResult>();

function seedAnalyses(): void {
  analyses.clear();
  // The seeded Demo B workflow is already analysed with all three inputs (C7).
  analyses.set('wf_demo_b', clone(analysisAll as AnalysisResult));
}
seedAnalyses();

/** Reset in-memory state (tests). */
export function resetWmwMock(): void {
  workflows = clone(workflowsFixture as Workflow[]);
  inputs.clear();
  runs.clear();
  seedAnalyses();
}

function find(id: ID): Workflow | undefined {
  return workflows.find((w) => w.id === id);
}

function usableModes(inp: WorkflowInput): string[] {
  const m: string[] = [];
  if (inp.modes.includes('text') && (inp.text?.description.trim().length ?? 0) >= MIN_TEXT_CHARS) m.push('text');
  if (inp.modes.includes('screenshots') && inp.screenshots?.length) m.push('screenshots');
  if (inp.modes.includes('video') && inp.video) m.push('video');
  return m.sort();
}

export const wmwMockService: WmwService = {
  async listWorkflows(status?: WorkflowStatus) {
    const list = workflows
      .filter((w) => !status || w.status === status)
      .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
    return later(ok(clone(list)));
  },

  async getWorkflow(id: ID) {
    const w = find(id);
    return later(w ? ok(clone(w)) : fail<Workflow>('NOT_FOUND', `Workflow ${id} not found`));
  },

  async createWorkflow(input: NewWorkflow) {
    const ts = now();
    const w: Workflow = {
      id: `wf_${Math.random().toString(36).slice(2, 12)}`,
      name: input.name.trim().replace(/\s+/g, ' '),
      category: input.category,
      applications: input.applications,
      frequency: input.frequency,
      steps: [],
      status: 'draft',
      createdAt: ts,
      updatedAt: ts,
    };
    workflows = [w, ...workflows];
    return later(ok(clone(w)));
  },

  async updateWorkflow(id: ID, patch: WorkflowPatch) {
    const w = find(id);
    if (!w) return later(fail<Workflow>('NOT_FOUND', `Workflow ${id} not found`));
    Object.assign(w, clone(patch), { updatedAt: now() });
    return later(ok(clone(w)));
  },

  async saveInputs(input: WorkflowInput) {
    const w = find(input.workflowId);
    if (!w) return later(fail<WorkflowInput>('NOT_FOUND', 'Workflow not found'));
    if (!input.privacyAcknowledged) return later(fail<WorkflowInput>('VALIDATION', 'Acknowledge the privacy notice.'));
    inputs.set(input.workflowId, clone(input));
    w.status = 'input_ready';
    w.updatedAt = now();
    return later(ok(clone(input)));
  },

  async uploadInputs(workflowId: ID, draft: InputDraft) {
    const w = find(workflowId);
    if (!w) return later(fail<WorkflowInput>('NOT_FOUND', 'Workflow not found'));
    const blockers = analyzeBlockers(draft).filter((b) => b !== 'textTooShort');
    if (blockers.length) return later(fail<WorkflowInput>('VALIDATION', `Inputs are not complete: ${blockers.join(', ')}`));
    const input = toWorkflowInput(workflowId, draft);
    inputs.set(workflowId, clone(input));
    w.status = 'input_ready';
    w.updatedAt = now();
    return later(ok(clone(input)), 600);
  },

  async getInputs(workflowId: ID) {
    const inp = inputs.get(workflowId);
    return later(inp ? ok(clone(inp)) : fail<WorkflowInput>('NOT_FOUND', 'No inputs saved for this workflow yet.'));
  },

  async analyze(id: ID) {
    const w = find(id);
    const inp = inputs.get(id);
    if (!w) return later(fail<AnalysisResult>('NOT_FOUND', 'Workflow not found'));
    const modes = inp ? usableModes(inp) : [];
    if (!inp || modes.length === 0) {
      return later(fail<AnalysisResult>('INSUFFICIENT_DATA', 'Add a description, screenshots or a recording first.'));
    }
    const thin =
      modes.length === 1 &&
      modes[0] === 'screenshots' &&
      (inp.screenshots?.length ?? 0) < 2 &&
      !inp.overallDescription?.trim() &&
      !inp.screenshots?.some((s) => s.description?.trim());
    const result = clone((thin ? analysisInsufficient : ANALYSIS[modes.join('+')]) as AnalysisResult);
    result.workflowId = id;
    if (result.status === 'analyzed') w.steps = clone(result.steps);
    analyses.set(id, clone(result));
    w.status = result.status;
    w.updatedAt = now();
    return later(ok(result), 900);
  },

  async getAnalysis(id: ID) {
    const w = find(id);
    const a = analyses.get(id);
    if (!w) return later(fail<AnalysisResult>('NOT_FOUND', 'Workflow not found'));
    if (!a) return later(fail<AnalysisResult>('NOT_FOUND', 'This workflow has not been analysed yet.'));
    const result = clone(a);
    if (result.status === 'analyzed' && w.steps.length) result.steps = clone(w.steps);
    return later(ok(result));
  },

  screenshotUrl(workflowId: ID, screenshotId: ID) {
    return inputs.get(workflowId)?.screenshots?.find((s) => s.id === screenshotId)?.objectUrl ?? null;
  },

  async getOpportunities(id: ID) {
    const w = find(id);
    if (!w) return later(fail<AutomationOpportunity[]>('NOT_FOUND', 'Workflow not found'));
    if (!w.steps.length) return later(fail<AutomationOpportunity[]>('INSUFFICIENT_DATA', 'Analyse the workflow first.'));
    const base = clone(opportunityFixture as AutomationOpportunity);
    // Demo B uses the stated 25 s per invoice (4.17 h/week) when no inputs were saved in this session.
    const seconds = inputs.get(id)?.manualSecondsPerRun ?? base.secondsPerTransaction;
    const est = computeSavings(seconds, w.frequency.perDay, w.frequency.workingDaysPerWeek, base.reductionPct);
    // Same rule as the API: under half an hour saved a week is not worth automating.
    const feasible = est.weeklySavingsHours >= 0.5;
    if (w.status === 'analyzed' || (w.status === 'not_feasible' && feasible)) {
      w.status = feasible ? 'automation_proposed' : 'not_feasible';
      w.updatedAt = now();
    }
    return later(
      ok([
        {
          ...base,
          id: `opp_${id}`,
          workflowId: id,
          feasibility: feasible ? base.feasibility : 'not_feasible',
          risks: feasible ? base.risks : ['The time saved is too small to be worth automating.', ...base.risks],
          stepIds: w.steps.map((s) => s.id),
          secondsPerTransaction: seconds,
          transactionsPerDay: w.frequency.perDay,
          workingDaysPerWeek: w.frequency.workingDaysPerWeek,
          weeklyManualHours: est.weeklyManualHours,
          weeklySavingsHours: est.weeklySavingsHours,
        },
      ]),
    );
  },

  async generateScript(id: ID) {
    if (!find(id)) return later(fail<AutomationScript>('NOT_FOUND', 'Workflow not found'));
    return later(ok(clone(scriptFixture as AutomationScript)), 900);
  },

  async testScript(scriptId: ID) {
    const n = (runs.get(scriptId) ?? 0) + 1;
    runs.set(scriptId, n);
    return later(ok(clone((n === 1 ? runFailed : runPassed) as AutomationTestResult)), 1200);
  },
};
