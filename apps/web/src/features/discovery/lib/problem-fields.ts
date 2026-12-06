import type { AiTask, ProblemStatement } from '@/contracts/discovery';
import type { FieldName, ProblemContent } from '../types';

export const REQUIRED_FIELDS: FieldName[] = [
  'businessObjective',
  'painPoints',
  'decisionToImprove',
  'decisionMaker',
  'currentProcess',
  'decisionFrequency',
  'targetVariable',
  'potentialAiTask',
  'successCriteria',
  'constraints',
];

export const OPTIONAL_FIELDS: FieldName[] = ['stakeholders', 'businessImpact'];

export const MANDATORY_FOR_APPROVAL: FieldName[] = ['businessObjective', 'decisionToImprove', 'decisionMaker'];

export const PANEL_ORDER: FieldName[] = [
  'businessObjective',
  'painPoints',
  'decisionToImprove',
  'decisionMaker',
  'currentProcess',
  'decisionFrequency',
  'targetVariable',
  'potentialAiTask',
  'successCriteria',
  'constraints',
  'stakeholders',
  'businessImpact',
];

export const LIST_FIELDS: FieldName[] = ['constraints', 'successCriteria', 'stakeholders', 'painPoints'];

export const AI_TASKS: AiTask[] = ['forecasting', 'classification', 'regression', 'clustering', 'rule_based', 'automation', 'unknown'];

export const FIELD_LABELS: Record<FieldName, { en: string; ar: string }> = {
  businessObjective: { en: 'Business objective', ar: 'الهدف من العمل' },
  decisionMaker: { en: 'Decision maker', ar: 'صاحب القرار' },
  decisionToImprove: { en: 'Decision to improve', ar: 'القرار المراد تحسينه' },
  currentProcess: { en: 'Current process', ar: 'الطريقة الحالية' },
  constraints: { en: 'Constraints', ar: 'القيود' },
  decisionFrequency: { en: 'Decision frequency', ar: 'تكرار القرار' },
  successCriteria: { en: 'Success criteria', ar: 'معايير النجاح' },
  potentialAiTask: { en: 'Potential AI task', ar: 'مهمة الذكاء الاصطناعي المحتملة' },
  targetVariable: { en: 'Target variable', ar: 'المتغير المستهدف' },
  stakeholders: { en: 'Stakeholders', ar: 'أصحاب المصلحة' },
  painPoints: { en: 'Pain points', ar: 'نقاط الألم' },
  businessImpact: { en: 'Business impact', ar: 'الأثر على العمل' },
};

export type FieldValues = Record<FieldName, string | string[] | null | undefined>;

export function emptyFields(): FieldValues {
  return {
    businessObjective: '',
    decisionMaker: '',
    decisionToImprove: '',
    currentProcess: '',
    constraints: [],
    decisionFrequency: '',
    successCriteria: [],
    potentialAiTask: 'unknown',
    targetVariable: null,
    stakeholders: [],
    painPoints: [],
    businessImpact: '',
  };
}

export function isFilled(fields: Partial<FieldValues>, name: FieldName): boolean {
  const value = fields[name];
  if (name === 'potentialAiTask') return value !== undefined && value !== null && value !== 'unknown';
  if (Array.isArray(value)) return value.length > 0;
  return value !== undefined && value !== null && String(value).trim() !== '';
}

export function missingFields(fields: Partial<FieldValues>): FieldName[] {
  return REQUIRED_FIELDS.filter((name) => !isFilled(fields, name));
}

export function filledCount(fields: Partial<FieldValues>): number {
  return REQUIRED_FIELDS.length - missingFields(fields).length;
}

export function fieldsOf(problem: ProblemStatement): FieldValues {
  const result = emptyFields();
  for (const name of PANEL_ORDER) {
    const value = problem[name];
    result[name] = Array.isArray(value) ? [...value] : (value ?? (name === 'targetVariable' ? null : ''));
  }
  return result;
}

export function contentOf(problem: ProblemStatement): ProblemContent {
  return {
    businessObjective: problem.businessObjective ?? '',
    decisionMaker: problem.decisionMaker ?? '',
    decisionToImprove: problem.decisionToImprove ?? '',
    currentProcess: problem.currentProcess ?? '',
    constraints: [...(problem.constraints ?? [])],
    decisionFrequency: problem.decisionFrequency ?? '',
    successCriteria: [...(problem.successCriteria ?? [])],
    potentialAiTask: problem.potentialAiTask ?? 'unknown',
    targetVariable: problem.targetVariable ?? '',
    stakeholders: [...(problem.stakeholders ?? [])],
    painPoints: [...(problem.painPoints ?? [])],
    businessImpact: problem.businessImpact ?? '',
    summary: problem.summary ?? '',
    assumptions: [...(problem.assumptions ?? [])],
    missingInformation: [...(problem.missingInformation ?? [])],
    initialRecommendation: problem.initialRecommendation ?? '',
  };
}

export function sameContent(a: ProblemContent, b: ProblemContent): boolean {
  return JSON.stringify(a) === JSON.stringify(b);
}

export function missingForApproval(problem: ProblemStatement | null): FieldName[] {
  if (!problem) return [...MANDATORY_FOR_APPROVAL];
  return MANDATORY_FOR_APPROVAL.filter((name) => !isFilled(problem as unknown as Partial<FieldValues>, name));
}
