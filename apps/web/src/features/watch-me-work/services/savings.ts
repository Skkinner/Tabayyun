/**
 * Time-saving calculator — same formula as apps/api/app/modules/wmw/services/opportunities.py
 * (WBS 4.5.1). Owner: Member 4.
 *
 *   weekly manual hours = seconds × transactions per day × working days ÷ 3600
 *   weekly savings      = weekly manual hours × reduction %
 *
 * Demo B: 25 s × 120 × 5 ÷ 3600 = 4.17 h/week. Every result is an estimate until a sandbox
 * run measures it.
 */
import type { Workflow } from '@/contracts/watch-me-work';

export const MIN_TEXT_CHARS = 40;
export const WEEKS_PER_YEAR = 52;
export const WEEKS_PER_MONTH = WEEKS_PER_YEAR / 12;

export interface SavingsEstimate {
  dailyManualHours: number;
  weeklyManualHours: number;
  monthlyManualHours: number;
  annualManualHours: number;
  weeklySavingsHours: number;
  annualSavingsHours: number;
  isEstimate: true;
}

const round2 = (x: number) => Math.round((x + Number.EPSILON) * 100) / 100;

export function computeSavings(
  secondsPerTransaction: number,
  transactionsPerDay: number,
  workingDaysPerWeek = 5,
  reductionPct = 100,
): SavingsEstimate {
  if (!(secondsPerTransaction > 0)) throw new RangeError('secondsPerTransaction must be > 0');
  if (!(transactionsPerDay > 0)) throw new RangeError('transactionsPerDay must be > 0');
  if (!(workingDaysPerWeek > 0 && workingDaysPerWeek <= 7)) throw new RangeError('workingDaysPerWeek must be in (0, 7]');
  if (!(reductionPct >= 0 && reductionPct <= 100)) throw new RangeError('reductionPct must be 0–100');
  const daily = (secondsPerTransaction * transactionsPerDay) / 3600;
  const weekly = daily * workingDaysPerWeek;
  const share = reductionPct / 100;
  return {
    dailyManualHours: round2(daily),
    weeklyManualHours: round2(weekly),
    monthlyManualHours: round2(weekly * WEEKS_PER_MONTH),
    annualManualHours: round2(weekly * WEEKS_PER_YEAR),
    weeklySavingsHours: round2(weekly * share),
    annualSavingsHours: round2(weekly * WEEKS_PER_YEAR * share),
    isEstimate: true,
  };
}

/**
 * Rough weekly manual hours for the workspace table: frequency × sum of step durations.
 * Returns null until the workflow has been analysed (no step durations yet).
 */
export function estimateWeeklyHours(w: Pick<Workflow, 'steps' | 'frequency'>): number | null {
  const loopSeconds = w.steps.reduce((s, step) => s + (step.estimatedSeconds ?? 0), 0);
  if (loopSeconds <= 0 || w.frequency.perDay <= 0) return null;
  return computeSavings(loopSeconds, w.frequency.perDay, w.frequency.workingDaysPerWeek || 5).weeklyManualHours;
}

/** Share of the journey done, used by the progress bar (mirrors PROGRESS in workflows.py). */
export const STATUS_PROGRESS: Record<Workflow['status'], number> = {
  draft: 10,
  input_ready: 25,
  analyzing: 35,
  needs_info: 35,
  analyzed: 50,
  automation_proposed: 65,
  testing: 80,
  approved: 100,
  not_feasible: 100,
  rejected: 100,
};

/** Where "Open" takes the user for a workflow in this status. */
export function nextRoute(w: Pick<Workflow, 'id' | 'status'>): string {
  const base = `/automations/${encodeURIComponent(w.id)}`;
  switch (w.status) {
    case 'draft':
    case 'input_ready':
    case 'needs_info':
      return `${base}/input`;
    case 'analyzing':
    case 'analyzed':
    case 'not_feasible':
      return `${base}/analysis`;
    case 'automation_proposed':
      return `${base}/opportunities`;
    case 'testing':
      return `${base}/test`;
    default:
      return `${base}/results`;
  }
}
