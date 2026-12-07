/**
 * Results-page numbers (WBS 4.6.2). Owner: Member 4.
 *
 * The test run gives, for the sample batch, the manual time (seconds per run × files, from the
 * user's inputs) and the script's time (measured in the sandbox, or simulated). Scaled to the
 * workflow's daily volume:
 *
 *   manual per day    = manual seconds per item × runs per day
 *   automated per day = script seconds per item × runs per day
 *   measured weekly saving = (manual per day − automated per day) × days ÷ 3600
 *
 * The calculator's estimate (weekly manual hours × reduction %) is kept next to it, never mixed.
 */
import type { AutomationOpportunity, AutomationTestResult, Workflow } from '@/contracts/watch-me-work';
import type { ApprovalRecord } from './wmw.service';

const round = (x: number, d = 2) => Math.round((x + Number.EPSILON) * 10 ** d) / 10 ** d;

export interface ResultNumbers {
  items: number;
  manualSecPerItem: number;
  automatedSecPerItem: number;
  manualMinPerDay: number;
  automatedMinPerDay: number;
  measuredWeeklySavingsHours: number;
  estimatedWeeklySavingsHours: number | null;
  matched: number;
  matchRate: number;
  simulated: boolean;
}

export function resultNumbers(
  run: AutomationTestResult,
  frequency: Workflow['frequency'],
  opportunity?: Pick<AutomationOpportunity, 'weeklySavingsHours'> | null,
): ResultNumbers {
  const items = Math.max(1, run.rowsCompared);
  const manual = run.manualDurationSec / items;
  const auto = run.automatedDurationSec / items;
  const perDay = frequency.perDay;
  const matched = Math.max(0, run.rowsCompared - run.mismatches);
  return {
    items,
    manualSecPerItem: round(manual, 1),
    automatedSecPerItem: round(auto, 2),
    manualMinPerDay: round((manual * perDay) / 60, 1),
    automatedMinPerDay: round((auto * perDay) / 60, 1),
    measuredWeeklySavingsHours: round((Math.max(0, manual - auto) * perDay * frequency.workingDaysPerWeek) / 3600),
    estimatedWeeklySavingsHours: opportunity ? opportunity.weeklySavingsHours : null,
    matched,
    matchRate: run.rowsCompared ? round(matched / run.rowsCompared, 3) : 0,
    simulated: run.simulated,
  };
}

/** Next steps for the user, from the run and the opportunity's risks. Keys into wmw.results.next.*. */
export function recommendations(run: AutomationTestResult, risks: string[]): { key: string; text?: string }[] {
  const out: { key: string; text?: string }[] = [];
  if (run.simulated) out.push({ key: 'runReal' });
  if (run.mismatches > 0) out.push({ key: 'fixMismatches' });
  out.push({ key: 'copyFirst' });
  for (const r of risks.slice(0, 3)) out.push({ key: 'risk', text: r });
  out.push({ key: 'keepScript' });
  return out;
}

/** A JSON record of the outcome, for the "Download results" button. */
export function resultsReport(input: {
  workflow: Workflow;
  opportunity: AutomationOpportunity | null;
  run: AutomationTestResult;
  history: ApprovalRecord[];
  scriptId: string;
  scriptVersion: number;
}): string {
  const n = resultNumbers(input.run, input.workflow.frequency, input.opportunity);
  return JSON.stringify(
    {
      workflow: { id: input.workflow.id, name: input.workflow.name, status: input.workflow.status, frequency: input.workflow.frequency },
      automation: input.opportunity && {
        title: input.opportunity.title,
        feasibility: input.opportunity.feasibility,
        technology: input.opportunity.technology,
        estimatedWeeklySavingsHours: input.opportunity.weeklySavingsHours,
        isEstimate: true,
      },
      script: { id: input.scriptId, version: input.scriptVersion },
      test: {
        status: input.run.status,
        simulated: input.run.simulated,
        rowsCompared: input.run.rowsCompared,
        mismatches: input.run.mismatches,
        manualDurationSec: input.run.manualDurationSec,
        automatedDurationSec: input.run.automatedDurationSec,
      },
      measured: {
        manualMinutesPerDay: n.manualMinPerDay,
        automatedMinutesPerDay: n.automatedMinPerDay,
        weeklySavingsHours: n.measuredWeeklySavingsHours,
      },
      approvals: input.history,
    },
    null,
    2,
  );
}
