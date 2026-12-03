/**
 * Pure helpers for the analysis page's step editor (WBS 4.4.3). Owner: Member 4.
 *
 * Every function returns a new list with `order` renumbered 1..n; changed steps get
 * `editedByUser: true` (the API marks them again on save, so both sides agree).
 */
import type { WorkflowStep } from '@/contracts/watch-me-work';

export type StepField = 'description' | 'application' | 'input' | 'output' | 'estimatedSeconds';

const renumber = (steps: WorkflowStep[]): WorkflowStep[] => steps.map((s, i) => ({ ...s, order: i + 1 }));

export function editStep(steps: WorkflowStep[], id: string, field: StepField, value: string): WorkflowStep[] {
  return renumber(
    steps.map((s) => {
      if (s.id !== id) return s;
      const next: WorkflowStep = { ...s, editedByUser: true };
      if (field === 'estimatedSeconds') {
        const n = Number(value.replace(/[٠-٩]/g, (d) => String('٠١٢٣٤٥٦٧٨٩'.indexOf(d))));
        if (value.trim() === '') delete next.estimatedSeconds;
        else if (Number.isFinite(n) && n >= 0) next.estimatedSeconds = n;
        return next;
      }
      if (field === 'input' || field === 'output') {
        if (value.trim() === '') delete next[field];
        else next[field] = value;
        return next;
      }
      next[field] = value;
      // Editing an inferred step means the user stands behind it.
      if (s.certainty === 'inferred') next.certainty = 'user_confirmed';
      return next;
    }),
  );
}

export function confirmStep(steps: WorkflowStep[], id: string): WorkflowStep[] {
  return renumber(
    steps.map((s) => (s.id === id && s.certainty === 'inferred' ? { ...s, certainty: 'user_confirmed', editedByUser: true } : s)),
  );
}

export function moveStep(steps: WorkflowStep[], id: string, delta: -1 | 1): WorkflowStep[] {
  const i = steps.findIndex((s) => s.id === id);
  const j = i + delta;
  if (i < 0 || j < 0 || j >= steps.length) return steps;
  const next = [...steps];
  [next[i], next[j]] = [next[j], next[i]];
  return renumber(next.map((s) => (s.id === id ? { ...s, editedByUser: true } : s)));
}

export function deleteStep(steps: WorkflowStep[], id: string): WorkflowStep[] {
  return renumber(steps.filter((s) => s.id !== id));
}

/** A new user step after `afterId` (or at the end). Starts empty: the user fills it in. */
export function addStep(steps: WorkflowStep[], afterId?: string): { steps: WorkflowStep[]; id: string } {
  const taken = new Set(steps.map((s) => s.id));
  let n = steps.length + 1;
  while (taken.has(`step-u${n}`)) n++;
  const id = `step-u${n}`;
  const step: WorkflowStep = {
    id,
    order: 0,
    description: '',
    application: '',
    evidence: [],
    confidence: 1,
    certainty: 'user_confirmed',
    repeated: false,
    editedByUser: true,
  };
  const at = afterId ? steps.findIndex((s) => s.id === afterId) + 1 : steps.length;
  const next = [...steps];
  next.splice(at <= 0 ? steps.length : at, 0, step);
  return { steps: renumber(next), id };
}

/** Steps the user still has to look at before continuing. */
export function unconfirmed(steps: WorkflowStep[]): WorkflowStep[] {
  return steps.filter((s) => s.certainty === 'inferred');
}

/** Steps that cannot be saved (empty description or application). */
export function incomplete(steps: WorkflowStep[]): WorkflowStep[] {
  return steps.filter((s) => !s.description.trim() || !s.application.trim());
}

export function sameSteps(a: WorkflowStep[], b: WorkflowStep[]): boolean {
  return JSON.stringify(a) === JSON.stringify(b);
}

/** "t=00:13" style label for a time in seconds. */
export function clock(sec: number): string {
  const s = Math.max(0, Math.floor(sec));
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}

export function totalSeconds(steps: WorkflowStep[]): number {
  return Math.round(steps.reduce((sum, s) => sum + (s.estimatedSeconds ?? 0), 0) * 10) / 10;
}
