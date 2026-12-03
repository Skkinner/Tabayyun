import type { ApiResponse, Locale } from '@/contracts/common';
import { DEMO_PROJECTS, FEASIBILITY, REPORTS } from '../mocks';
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
  getReport: (projectId, locale: Locale) =>
    respond(() => {
      const demo = demoOf(projectId) === 'C' ? 'C' : 'A';
      return { ...REPORTS[demo][locale], projectId };
    }),
};
