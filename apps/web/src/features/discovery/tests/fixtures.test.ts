import './reset-storage';
import { describe, expect, it } from 'vitest';
import { DEMO_PROJECTS, FEASIBILITY, INTERVIEWS, PREFILL, PROBLEMS, REPORTS, SCRIPT } from '../mocks';
import { PANEL_ORDER } from '../lib/problem-fields';

describe('discovery fixtures', () => {
  it('has Demo A and Demo C projects with every stage', () => {
    expect(DEMO_PROJECTS.map((project) => project.demo)).toEqual(['A', 'C']);
    for (const project of DEMO_PROJECTS) expect(Object.keys(project.stages)).toHaveLength(8);
  });

  it('covers go, no_go and needs_more_data in both languages with a note on every criterion', () => {
    for (const locale of ['en', 'ar'] as const) {
      const results = Object.values(FEASIBILITY[locale]);
      expect(results.map((result) => result.decision).sort()).toEqual(['go', 'needs_more_data', 'no_go']);
      for (const result of results) {
        expect(result.criteria).toHaveLength(6);
        for (const criterion of result.criteria) expect(criterion.note.length).toBeGreaterThan(0);
        expect(result.ruleAlternative.length).toBeGreaterThan(0);
        for (const evaluation of result.evaluations) expect(evaluation.illustrative).toBe(false);
      }
    }
    expect(FEASIBILITY.en.go.evaluations.map((item) => item.value)).toEqual(FEASIBILITY.ar.go.evaluations.map((item) => item.value));
    expect(FEASIBILITY.ar.go.criteria[0].note).toMatch(/عدد الصفوف/);
  });

  it('has 11 report sections in English and Arabic', () => {
    expect(REPORTS.A.en.sections).toHaveLength(11);
    expect(REPORTS.A.ar.sections).toHaveLength(11);
    expect(REPORTS.A.ar.locale).toBe('ar');
    expect(REPORTS.C.en.sections[0].key).toBe('executive_summary');
  });

  it('has complete problem statements for both demos', () => {
    for (const problem of Object.values(PROBLEMS)) {
      for (const name of PANEL_ORDER) expect(problem).toHaveProperty(name);
      expect(problem.origin).toBe('simulated');
    }
    expect(PROBLEMS.A.potentialAiTask).toBe('forecasting');
    expect(PROBLEMS.C.potentialAiTask).toBe('classification');
  });

  it('has finished interview transcripts within 8 answers', () => {
    for (const demo of ['A', 'C'] as const) {
      for (const locale of ['en', 'ar'] as const) {
        const fixture = INTERVIEWS[demo][locale];
        expect(fixture.finished).toBe(true);
        expect(fixture.progress.userTurns).toBeLessThanOrEqual(8);
        expect(fixture.messages.at(-1)?.kind).toBe('summary');
      }
    }
  });

  it('has an 8-question bilingual script with suggestions for both demos', () => {
    expect(SCRIPT.questions).toHaveLength(8);
    for (const question of SCRIPT.questions) {
      expect(question.en.length).toBeGreaterThan(0);
      expect(question.ar.length).toBeGreaterThan(0);
      expect(question.suggestions.A?.ar).toHaveLength(1);
      expect(question.suggestions.C?.en).toHaveLength(1);
    }
    expect(PREFILL.A.ar.name.length).toBeGreaterThan(0);
  });
});
