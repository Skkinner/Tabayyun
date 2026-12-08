/**
 * Watch Me Work mock implementation (WBS 4.1.1). Owner: Member 4.
 *
 * Returns the Demo B fixtures from ../mocks (byte-identical to the backend fixtures; see
 * apps/api/app/modules/wmw/fixtures/build_fixtures.py). State lives in memory for the
 * session. The analysis fixture is chosen from the saved input combination (C1–C7, or
 * insufficient for one screenshot alone). Test runs: run 1 fails, run 2 passes.
 */
import type { ApiResponse, ID } from '@/contracts/common';
import { emitAgentEvent } from '@/lib/agent-events';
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
import desktopFixture from '../mocks/script.desktop.json';
import scriptFixture from '../mocks/script.demo_b.json';
import runFailed from '../mocks/test-run.failed.json';
import runPassed from '../mocks/test-run.passed.json';
import workflowsFixture from '../mocks/workflows.json';
import { computeSavings, MIN_TEXT_CHARS } from './savings';
import type { AnalysisResult, ApprovalRecord, Keyframe, LabState, NewWorkflow, WmwService, WorkflowPatch } from './wmw.service';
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
/** Scripts in creation order (last = latest for its workflow) and the user's decisions. */
const scripts = new Map<ID, { workflowId: ID; script: AutomationScript; lastRun?: AutomationTestResult }>();
const decisions = new Map<ID, ApprovalRecord[]>();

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
  scripts.clear();
  decisions.clear();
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

/** Simulated analysis progress on the platform event bus (the page's progress bar reads it). */
const MODE_STEP: Record<string, string> = {
  text: 'Read the description',
  screenshots: 'Read the screenshots',
  video: 'Read the recording',
};

function emitAnalysisProgress(workflowId: ID, modes: string[]) {
  const base = { agent: 'workflow_analysis' as const, scope: { workflowId }, simulated: true };
  emitAgentEvent({ ...base, action: 'Started analysis', status: 'running', progress: 0.05 });
  modes.forEach((m, i) =>
    emitAgentEvent({ ...base, action: MODE_STEP[m] ?? m, status: 'succeeded', progress: 0.1 + (0.7 * (i + 1)) / modes.length }),
  );
  emitAgentEvent({ ...base, action: 'Analysis finished', status: 'succeeded', progress: 1 });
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
    emitAnalysisProgress(id, modes);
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

  /** Mock: one key moment per distinct video timestamp in the analysis (no images). */
  async getKeyframes(workflowId: ID) {
    if (!find(workflowId)) return later(fail<Keyframe[]>('NOT_FOUND', 'Workflow not found'));
    const spans = new Map<number, number>();
    for (const s of analyses.get(workflowId)?.steps ?? []) {
      for (const e of s.evidence) {
        if (e.source === 'video' && e.startSec != null) spans.set(e.startSec, e.endSec ?? e.startSec);
      }
    }
    const keyframes = [...spans.entries()]
      .sort(([a], [b]) => a - b)
      .slice(0, 30)
      .map(([startSec, endSec], index) => ({ index, startSec, endSec }));
    return later(ok(keyframes));
  },

  keyframeUrl() {
    return null;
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
    const script = { ...clone(scriptFixture as AutomationScript), id: `scr_${Math.random().toString(36).slice(2, 10)}`, opportunityId: `opp_${id}` };
    scripts.set(script.id, { workflowId: id, script });
    return later(ok(clone(script)), 900);
  },

  async generateDesktopScript(id: ID) {
    const w = find(id);
    if (!w) return later(fail<AutomationScript>('NOT_FOUND', 'Workflow not found'));
    if (!w.steps.length) return later(fail<AutomationScript>('INSUFFICIENT_DATA', 'Confirm the steps first'));
    // Download only: not stored as the lab script, never "run".
    return later(ok({ ...clone(desktopFixture as AutomationScript), opportunityId: `opp_${id}` }), 700);
  },

  async testScript(scriptId: ID) {
    const entry = scripts.get(scriptId);
    const n = (runs.get(scriptId) ?? 0) + 1;
    runs.set(scriptId, n);
    const result = { ...clone((n === 1 ? runFailed : runPassed) as AutomationTestResult), id: `run_${n}_${scriptId}`, scriptId };
    if (entry) {
      entry.lastRun = clone(result);
      const w = find(entry.workflowId);
      if (w?.status === 'automation_proposed') w.status = 'testing';
    }
    return later(ok(result), 1200);
  },

  async getLab(workflowId: ID) {
    if (!find(workflowId)) return later(fail<LabState>('NOT_FOUND', `Workflow ${workflowId} not found`));
    const mine = [...scripts.values()].filter((s) => s.workflowId === workflowId);
    const latest = mine[mine.length - 1];
    const supporting = inputs.get(workflowId)?.supportingFiles?.map((f) => f.name).sort() ?? [];
    const expected = supporting.find((n) => /^expected.*\.(xlsx|csv)$/i.test(n)) ?? null;
    const samples: LabState['samples'] = supporting.length
      ? { source: 'uploaded', inputs: supporting.filter((n) => n !== expected), expected }
      : workflowId === 'wf_demo_b'
        ? { source: 'demo', inputs: Array.from({ length: 10 }, (_, i) => `INV-${1001 + i}.pdf`), expected: 'expected.xlsx' }
        : { source: 'none', inputs: [] };
    return later(
      ok<LabState>({
        script: latest ? clone(latest.script) : null,
        lastRun: latest?.lastRun ? clone(latest.lastRun) : null,
        samples,
        history: clone(decisions.get(workflowId) ?? []),
        // Same rule as the API: inputs saved after the script, and not analysed again yet.
        stale: latest && ['draft', 'input_ready', 'analyzing', 'needs_info'].includes(find(workflowId)!.status) ? 'inputs_changed' : null,
      }),
    );
  },

  async getScript(scriptId: ID) {
    const entry = scripts.get(scriptId);
    return later(entry ? ok(clone(entry.script)) : fail<AutomationScript>('NOT_FOUND', 'Script not found'));
  },

  async decideScript(scriptId: ID, decision: ApprovalRecord['decision'], note?: string) {
    const entry = scripts.get(scriptId);
    if (!entry) return later(fail<ApprovalRecord>('NOT_FOUND', 'Script not found'));
    const mine = [...scripts.values()].filter((s) => s.workflowId === entry.workflowId);
    if (mine[mine.length - 1]?.script.id !== scriptId) {
      return later(fail<ApprovalRecord>('VALIDATION', 'Only the latest script version can be approved or rejected.'));
    }
    if (decision === 'approved' && entry.lastRun?.status !== 'passed') {
      return later(fail<ApprovalRecord>('VALIDATION', 'Run the test and get a passing result before approving.'));
    }
    const rec: ApprovalRecord = { id: `apr_${Math.random().toString(36).slice(2, 10)}`, scriptId, decision, note: note?.trim() || null, decidedAt: now() };
    decisions.set(entry.workflowId, [...(decisions.get(entry.workflowId) ?? []), rec]);
    const w = find(entry.workflowId);
    if (w) {
      w.status = decision;
      w.updatedAt = now();
    }
    return later(ok(clone(rec)));
  },
};
