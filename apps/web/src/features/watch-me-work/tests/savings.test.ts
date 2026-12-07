import { describe, expect, it } from 'vitest';
import { computeSavings, estimateWeeklyHours, nextRoute } from '../services/savings';
import { parseNumber, toNewWorkflow, validateNewWorkflow, DEMO_B_VALUES, EMPTY_VALUES } from '../components/new/validation';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

describe('computeSavings (same formula as the backend)', () => {
  it('Demo B is 4.17 h/week', () => {
    const e = computeSavings(25, 120, 5, 100);
    expect(e.weeklyManualHours).toBe(4.17);
    expect(e.dailyManualHours).toBe(0.83);
    expect(e.isEstimate).toBe(true);
  });
  it('reduction applies to savings only', () => {
    const e = computeSavings(25, 120, 5, 90);
    expect(e.weeklyManualHours).toBe(4.17);
    expect(e.weeklySavingsHours).toBe(3.75);
  });
  it('rejects invalid inputs', () => {
    expect(() => computeSavings(0, 120)).toThrow();
    expect(() => computeSavings(25, 120, 8)).toThrow();
    expect(() => computeSavings(25, 120, 5, 120)).toThrow();
  });
  it('estimates from step durations, null before analysis', () => {
    expect(estimateWeeklyHours({ steps: [], frequency: { perDay: 120, workingDaysPerWeek: 5 } })).toBeNull();
  });
  it('routes each status to the right step', () => {
    expect(nextRoute({ id: 'wf1', status: 'draft' })).toBe('/automations/wf1/input');
    expect(nextRoute({ id: 'wf1', status: 'analyzed' })).toBe('/automations/wf1/analysis');
    expect(nextRoute({ id: 'wf1', status: 'testing' })).toBe('/automations/wf1/test');
    expect(nextRoute({ id: 'wf1', status: 'approved' })).toBe('/automations/wf1/results');
  });
});

describe('Create workflow validation', () => {
  it('empty form reports required fields', () => {
    expect(validateNewWorkflow(EMPTY_VALUES)).toEqual({
      name: 'nameRequired',
      category: 'categoryRequired',
      perDay: 'perDayInvalid',
    });
  });
  it('Demo B prefill is valid', () => {
    expect(validateNewWorkflow(DEMO_B_VALUES)).toEqual({});
    expect(toNewWorkflow(DEMO_B_VALUES).frequency).toEqual({ perDay: 120, workingDaysPerWeek: 5 });
  });
  it('accepts Arabic-Indic digits and thousands separators', () => {
    expect(parseNumber('١٢٠')).toBe(120);
    expect(parseNumber('1,200')).toBe(1200);
    expect(validateNewWorkflow({ ...DEMO_B_VALUES, workingDays: '٨' }).workingDays).toBe('workingDaysInvalid');
  });
  it('limits applications and outcome length', () => {
    const many = Array.from({ length: 13 }, (_, i) => `App ${i}`);
    expect(validateNewWorkflow({ ...DEMO_B_VALUES, applications: many }).applications).toBe('tooManyApps');
    expect(validateNewWorkflow({ ...DEMO_B_VALUES, expectedOutcome: 'x'.repeat(501) }).expectedOutcome).toBe('outcomeTooLong');
  });
});

describe('messages', () => {
  const keys = (o: object, p = ''): string[] =>
    Object.entries(o).flatMap(([k, v]) => (typeof v === 'object' && v ? keys(v, `${p}${k}.`) : [`${p}${k}`]));
  it('en and ar have identical keys', () => {
    expect(keys(ar).sort()).toEqual(keys(en).sort());
  });
  it('Arabic UI text uses Western digits', () => {
    expect(JSON.stringify(ar)).not.toMatch(/[٠-٩]/);
  });
});
