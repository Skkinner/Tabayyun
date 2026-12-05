import type { ApiResponse, Locale } from '@/contracts/common';
import type { DiagnosticReport } from '@/contracts/feasibility';
import { DEMO_PROJECTS, FEASIBILITY, REPORT_EVIDENCE, REPORTS } from '../mocks';
import type { FeasibilityOptions } from '../types';
import type { DiscoveryService } from './discovery.service';
import {
  EngineError,
  loadRecord,
  mockApproveProblem,
  mockGetInterview,
  mockGetProblem,
  mockProblemVersions,
  mockSendInterview,
  mockUpdateProblem,
} from './scripted-interviewer';
import { readJson, writeJson } from './storage';

export const MOCK_DELAY_MS = process.env.NODE_ENV === 'test' ? 0 : 350;

function respond<T>(work: () => T): Promise<ApiResponse<T>> {
  return new Promise((resolve) => {
    setTimeout(() => {
      const requestId = 'mock_' + Math.random().toString(16).slice(2, 10);
      try {
        resolve({ ok: true, data: work(), origin: 'simulated', requestId });
      } catch (caught) {
        if (caught instanceof EngineError) {
          resolve({ ok: false, error: { code: caught.code, message: caught.message, details: caught.details }, requestId });
          return;
        }
        resolve({ ok: false, error: { code: 'UNKNOWN', message: 'Mock service error', details: { retry: true } }, requestId });
      }
    }, MOCK_DELAY_MS);
  });
}

function demoOf(projectId: string): 'A' | 'C' | undefined {
  return loadRecord(projectId).project?.demo ?? DEMO_PROJECTS.find((project) => project.id === projectId)?.demo;
}

interface MockReportState {
  approvedAt: string | null;
  generatedAt: string | null;
}

function reportKey(projectId: string): string {
  return `talia-discovery:report:${projectId}`;
}

function reportDemo(projectId: string): 'A' | 'C' {
  return demoOf(projectId) === 'C' ? 'C' : 'A';
}

function mockReport(projectId: string, locale: Locale): DiagnosticReport {
  const state = readJson<MockReportState>(reportKey(projectId), { approvedAt: null, generatedAt: null });
  const fixture = REPORTS[reportDemo(projectId)][locale];
  return {
    ...fixture,
    id: `rep_${projectId}_${locale}`,
    projectId,
    generatedAt: state.generatedAt ?? fixture.generatedAt,
    status: state.approvedAt ? 'approved' : 'draft',
    approvedAt: state.approvedAt ?? undefined,
  };
}

function mockGenerateReport(projectId: string, locale: Locale): DiagnosticReport {
  writeJson(reportKey(projectId), { approvedAt: null, generatedAt: new Date().toISOString() });
  return mockReport(projectId, locale);
}

function mockApproveReport(projectId: string, locale: Locale): DiagnosticReport {
  const evidence = REPORT_EVIDENCE[reportDemo(projectId)];
  if (!evidence.en.grounding.passed || !evidence.ar.grounding.passed) {
    throw new EngineError('VALIDATION', 'The report has numbers that are not in the inputs.', { groundingFailed: true });
  }
  const state = readJson<MockReportState>(reportKey(projectId), { approvedAt: null, generatedAt: null });
  writeJson(reportKey(projectId), { ...state, approvedAt: new Date().toISOString() });
  return mockReport(projectId, locale);
}

export const mockDiscoveryService: DiscoveryService = {
  getInterview: (projectId) => respond(() => mockGetInterview(projectId)),
  sendInterview: (projectId, body) => respond(() => mockSendInterview(projectId, body)),
  getProblem: (projectId) => respond(() => mockGetProblem(projectId)),
  updateProblem: (projectId, patch) => respond(() => mockUpdateProblem(projectId, patch)),
  approveProblem: (projectId) => respond(() => mockApproveProblem(projectId)),
  getProblemVersions: (projectId) => respond(() => mockProblemVersions(projectId)),
  getFeasibility: (projectId, options: FeasibilityOptions = {}) =>
    respond(() => {
      const chosen = options.scenario ?? (demoOf(projectId) === 'C' ? 'no_go' : 'go');
      return { ...FEASIBILITY[options.locale ?? 'en'][chosen], projectId };
    }),
  getReport: (projectId, locale: Locale) => respond(() => mockReport(projectId, locale)),
  getReportEvidence: (projectId, locale: Locale) =>
    respond(() => ({ ...REPORT_EVIDENCE[reportDemo(projectId)][locale], projectId })),
  generateReport: (projectId, locale: Locale) => respond(() => mockGenerateReport(projectId, locale)),
  approveReport: (projectId, locale: Locale) => respond(() => mockApproveReport(projectId, locale)),
};
