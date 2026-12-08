/**
 * Validation for the Create workflow form (P14a). Owner: Member 4.
 * Mirrors NewWorkflowInput in apps/api/app/modules/wmw/schemas.py. Returns message keys in
 * the "wmw.new.validation" namespace so the component shows them in Arabic or English.
 */
import type { NewWorkflow, WorkflowCategory } from '../../services/wmw.service';

export const CATEGORIES: WorkflowCategory[] = [
  'data_entry',
  'reporting',
  'consolidation',
  'form_filling',
  'file_management',
  'other',
];

export interface NewWorkflowValues {
  name: string;
  category: WorkflowCategory | '';
  applications: string[];
  perDay: string;
  workingDays: string;
  expectedOutcome: string;
}

export type FieldKey = 'name' | 'category' | 'applications' | 'perDay' | 'workingDays' | 'expectedOutcome';
export type ValidationKey =
  | 'nameRequired'
  | 'nameTooLong'
  | 'categoryRequired'
  | 'perDayInvalid'
  | 'workingDaysInvalid'
  | 'tooManyApps'
  | 'outcomeTooLong';

export const EMPTY_VALUES: NewWorkflowValues = {
  name: '',
  category: '',
  applications: [],
  perDay: '',
  workingDays: '5',
  expectedOutcome: '',
};

export const DEMO_B_VALUES: NewWorkflowValues = {
  name: 'Invoice data entry',
  category: 'data_entry',
  applications: ['Outlook', 'Adobe Reader', 'Excel'],
  perDay: '120',
  workingDays: '5',
  expectedOutcome: 'Each invoice number, date and total is in the Excel register.',
};

/** Accepts Western or Arabic-Indic digits (users may type either). */
export function parseNumber(raw: string): number {
  const western = raw.trim().replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660)).replace(/[,٬]/g, '');
  return western === '' ? Number.NaN : Number(western);
}

export function validateNewWorkflow(v: NewWorkflowValues): Partial<Record<FieldKey, ValidationKey>> {
  const errors: Partial<Record<FieldKey, ValidationKey>> = {};
  const name = v.name.trim().replace(/\s+/g, ' ');
  if (name.length < 3) errors.name = 'nameRequired';
  else if (name.length > 120) errors.name = 'nameTooLong';
  if (!v.category) errors.category = 'categoryRequired';
  if (v.applications.length > 12) errors.applications = 'tooManyApps';
  const perDay = parseNumber(v.perDay);
  if (!Number.isFinite(perDay) || perDay < 1 || perDay > 10000) errors.perDay = 'perDayInvalid';
  const days = parseNumber(v.workingDays);
  if (!Number.isInteger(days) || days < 1 || days > 7) errors.workingDays = 'workingDaysInvalid';
  if (v.expectedOutcome.trim().length > 500) errors.expectedOutcome = 'outcomeTooLong';
  return errors;
}

export function toNewWorkflow(v: NewWorkflowValues): NewWorkflow {
  return {
    name: v.name.trim().replace(/\s+/g, ' '),
    category: v.category as WorkflowCategory,
    applications: v.applications,
    frequency: { perDay: parseNumber(v.perDay), workingDaysPerWeek: parseNumber(v.workingDays) },
    expectedOutcome: v.expectedOutcome.trim() || undefined,
  };
}
