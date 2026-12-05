import type { DiagnosticReport, FeasibilityResult } from '@/contracts/feasibility';
import type { ModuleSummary } from '@/contracts/agents';
import type { InterviewMessage, ProblemStatement } from '@/contracts/discovery';
import type { Project } from '@/contracts/project';
import type { FieldName, InterviewProgress, ReportEvidence } from '../types';
import feasibilityGoAr from './fixtures/feasibility.go.ar.json';
import feasibilityGo from './fixtures/feasibility.go.json';
import feasibilityNeedsMoreDataAr from './fixtures/feasibility.needs_more_data.ar.json';
import feasibilityNeedsMoreData from './fixtures/feasibility.needs_more_data.json';
import feasibilityNoGoAr from './fixtures/feasibility.no_go.ar.json';
import feasibilityNoGo from './fixtures/feasibility.no_go.json';
import interviewDemoAAr from './fixtures/interview.demo_a.ar.json';
import interviewDemoAEn from './fixtures/interview.demo_a.json';
import interviewDemoCAr from './fixtures/interview.demo_c.ar.json';
import interviewDemoCEn from './fixtures/interview.demo_c.json';
import interviewScript from './fixtures/interview_script.json';
import prefill from './fixtures/new_project_prefill.json';
import problemDemoA from './fixtures/problem.demo_a.json';
import problemDemoC from './fixtures/problem.demo_c.json';
import projects from './fixtures/projects.json';
import reportDemoAAr from './fixtures/report.ar.json';
import reportDemoAEn from './fixtures/report.en.json';
import reportDemoCAr from './fixtures/report.demo_c.ar.json';
import reportDemoCEn from './fixtures/report.demo_c.en.json';
import evidenceDemoAAr from './fixtures/report_evidence.demo_a.ar.json';
import evidenceDemoAEn from './fixtures/report_evidence.demo_a.en.json';
import evidenceDemoCAr from './fixtures/report_evidence.demo_c.ar.json';
import evidenceDemoCEn from './fixtures/report_evidence.demo_c.en.json';
import moduleSummary from './fixtures/summary.json';

type Bilingual<T> = { en: T; ar: T };

export interface ScriptQuestion {
  key: string;
  fields: FieldName[];
  en: string;
  ar: string;
  suggestions: Partial<Record<'A' | 'C', Bilingual<string[]>>>;
}

export interface InterviewScript {
  version: string;
  maxTurns: number;
  questions: ScriptQuestion[];
  clarification: Bilingual<string>;
  vagueMarkers: string[];
  aiTaskKeywords: { task: string; words: string[] }[];
  recommendations: Record<string, Bilingual<string>>;
  assumptions: Bilingual<string[]>;
  summaryReply: Bilingual<string>;
  missingReply: Bilingual<string>;
}

export interface InterviewFixture {
  project: Project;
  locale: 'en' | 'ar';
  answers: string[];
  messages: InterviewMessage[];
  problem: ProblemStatement;
  progress: InterviewProgress;
  finished: boolean;
}

export type ProjectPrefill = Pick<Project, 'name' | 'organization' | 'industry' | 'initialProblem' | 'desiredOutcome' | 'notes'>;

export const SCRIPT = interviewScript as unknown as InterviewScript;
export const DEMO_PROJECTS = projects as unknown as Project[];
export const PREFILL = prefill as unknown as Record<'A' | 'C', Bilingual<ProjectPrefill>>;
export const PROBLEMS = { A: problemDemoA, C: problemDemoC } as unknown as Record<'A' | 'C', ProblemStatement>;
export const INTERVIEWS = {
  A: { en: interviewDemoAEn, ar: interviewDemoAAr },
  C: { en: interviewDemoCEn, ar: interviewDemoCAr },
} as unknown as Record<'A' | 'C', Bilingual<InterviewFixture>>;
export const FEASIBILITY = {
  en: { go: feasibilityGo, no_go: feasibilityNoGo, needs_more_data: feasibilityNeedsMoreData },
  ar: { go: feasibilityGoAr, no_go: feasibilityNoGoAr, needs_more_data: feasibilityNeedsMoreDataAr },
} as unknown as Bilingual<Record<FeasibilityResult['decision'], FeasibilityResult>>;
export const REPORTS = {
  A: { en: reportDemoAEn, ar: reportDemoAAr },
  C: { en: reportDemoCEn, ar: reportDemoCAr },
} as unknown as Record<'A' | 'C', Bilingual<DiagnosticReport>>;
export const REPORT_EVIDENCE = {
  A: { en: evidenceDemoAEn, ar: evidenceDemoAAr },
  C: { en: evidenceDemoCEn, ar: evidenceDemoCAr },
} as unknown as Record<'A' | 'C', Bilingual<ReportEvidence>>;
export const MODULE_SUMMARY = moduleSummary as unknown as ModuleSummary;
