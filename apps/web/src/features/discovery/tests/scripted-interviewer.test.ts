import './reset-storage';
import { describe, expect, it } from 'vitest';
import { DEMO_PROJECTS, INTERVIEWS, SCRIPT } from '../mocks';
import {
  EngineError,
  detectAiTask,
  isVague,
  maskPersonalData,
  mockApproveProblem,
  mockGetInterview,
  mockProblemVersions,
  mockSendInterview,
  mockUpdateProblem,
  normalize,
  quoteIsFromUser,
  splitItems,
} from '../services/scripted-interviewer';
import { contentOf } from '../lib/problem-fields';

function runDemo(demo: 'A' | 'C', locale: 'en' | 'ar') {
  const project = DEMO_PROJECTS.find((item) => item.demo === demo)!;
  mockSendInterview(project.id, { action: 'start', locale, project: { ...project } });
  let last = null;
  for (const question of SCRIPT.questions) {
    last = mockSendInterview(project.id, { action: 'answer', text: question.suggestions[demo]![locale][0], locale });
  }
  return { project, last: last!, state: mockGetInterview(project.id) };
}

describe('text rules shared with the Python engine', () => {
  it('normalizes Arabic letter variants and punctuation', () => {
    expect(normalize('الإدارةُ، العامة!')).toBe('الاداره العامه');
  });

  it('accepts real quotes and rejects invented ones', () => {
    expect(quoteIsFromUser('number of ER visits', 'We need the number of ER visits per shift.')).toBe(true);
    expect(quoteIsFromUser('we use SAP workforce', 'Each hospital emails counts in Excel.')).toBe(false);
  });

  it('detects vague answers and AI tasks with word boundaries', () => {
    expect(isVague('not sure')).toBe(true);
    expect(isVague('I am not sure about the exact number, but we roster nurses every day for 14 days')).toBe(false);
    expect(isVague('مدري والله')).toBe(true);
    expect(isVague('Rosters are set every day for the next 14 days.')).toBe(false);
    expect(detectAiTask('هل سيتأخر الترخيص أم لا')).toBe('classification');
    expect(detectAiTask('الأهلية للبرنامج')).toBe('unknown');
  });

  it('splits lists on English and Arabic separators', () => {
    expect(splitItems('ER managers, nursing supervisors, and the cluster team')).toEqual(['ER managers', 'nursing supervisors', 'the cluster team']);
    expect(splitItems('أ، ب، ج')).toEqual(['أ', 'ب', 'ج']);
  });

  it('masks phone numbers, IDs and emails', () => {
    const masked = maskPersonalData('Call 0551234567, ID 1012345678, sara@moh.gov.sa');
    expect(masked).toBe('Call [PHONE], ID [NATIONAL_ID], [EMAIL]');
  });
});

describe('mock interview matches the backend fixtures', () => {
  for (const demo of ['A', 'C'] as const) {
    for (const locale of ['en', 'ar'] as const) {
      it(`reproduces Demo ${demo} in ${locale}`, () => {
        const { state } = runDemo(demo, locale);
        const fixture = INTERVIEWS[demo][locale];
        expect(state.messages.map((message) => message.text)).toEqual(fixture.messages.map((message) => message.text));
        expect(state.messages.map((message) => message.kind)).toEqual(fixture.messages.map((message) => message.kind));
        expect(state.messages.filter((m) => m.role === 'agent').map((m) => m.fieldsUpdated)).toEqual(
          fixture.messages.filter((m) => m.role === 'agent').map((m) => m.fieldsUpdated),
        );
        expect(contentOf(state.problem!)).toEqual(contentOf(fixture.problem));
        expect(state.finished).toBe(true);
      });
    }
  }
});

describe('mock interview behaviour', () => {
  const project = { id: 'proj_test', initialProblem: 'We want a dashboard for ER during Hajj.', demo: 'A' as const };

  it('asks for clarification once, then moves on', () => {
    mockSendInterview(project.id, { action: 'start', locale: 'en', project });
    const first = mockSendInterview(project.id, { action: 'answer', text: 'not sure', locale: 'en' });
    expect(first.reply.kind).toBe('clarification');
    const second = mockSendInterview(project.id, { action: 'answer', text: "I don't know, maybe", locale: 'en' });
    expect(second.reply.kind).toBe('question');
    expect(second.reply.text).toBe(SCRIPT.questions[1].en);
  });

  it('finishing early lists missing information', () => {
    mockSendInterview(project.id, { action: 'start', locale: 'en', project });
    mockSendInterview(project.id, { action: 'answer', text: SCRIPT.questions[0].suggestions.A!.en[0], locale: 'en' });
    const result = mockSendInterview(project.id, { action: 'finish', locale: 'en' });
    expect(result.finished).toBe(true);
    expect(result.problem.missingInformation).toContain('Target variable');
  });

  it('start is idempotent and rejects empty answers', () => {
    mockSendInterview(project.id, { action: 'start', locale: 'en', project });
    mockSendInterview(project.id, { action: 'start', locale: 'en', project });
    expect(mockGetInterview(project.id).messages).toHaveLength(1);
    expect(() => mockSendInterview(project.id, { action: 'answer', text: '  ', locale: 'en' })).toThrow();
  });

  it('versions the problem statement after approval', () => {
    const { project: demoProject } = runDemo('A', 'en');
    const approved = mockApproveProblem(demoProject.id);
    expect(approved.status).toBe('approved');
    const unchanged = mockUpdateProblem(demoProject.id, { version: 1, decisionMaker: approved.decisionMaker });
    expect(unchanged.version).toBe(1);
    const edited = mockUpdateProblem(demoProject.id, { version: 1, decisionMaker: 'Operations director' });
    expect(edited.version).toBe(2);
    expect(edited.status).toBe('needs_review');
    expect(edited.origin).toBe('user');
    expect(edited.targetVariable).toBe(approved.targetVariable);
    expect(mockProblemVersions(demoProject.id).map((item) => item.status)).toEqual(['approved', 'needs_review']);
  });

  it('rejects a stale version and approval without mandatory fields', () => {
    mockSendInterview(project.id, { action: 'start', locale: 'en', project });
    mockSendInterview(project.id, { action: 'answer', text: SCRIPT.questions[0].suggestions.A!.en[0], locale: 'en' });
    mockSendInterview(project.id, { action: 'finish', locale: 'en' });
    expect(() => mockApproveProblem(project.id)).toThrowError(EngineError);
    try {
      mockApproveProblem(project.id);
    } catch (error) {
      expect((error as EngineError).details).toEqual({ missing: ['decisionToImprove', 'decisionMaker'] });
    }
    expect(() => mockUpdateProblem(project.id, { version: 7, decisionMaker: 'x' })).toThrowError(/changed since you opened it/);
  });
});
