import type { ApiResponse, Locale } from '@/contracts/common';
import type { ProblemStatement } from '@/contracts/discovery';
import type { DiagnosticReport, FeasibilityResult } from '@/contracts/feasibility';
import type {
  FeasibilityOptions,
  InterviewRequest,
  InterviewState,
  InterviewTurnResult,
  ProblemPatch,
  ProblemVersion,
  ReportEvidence,
} from '../types';
import { apiDiscoveryService } from './discovery.api';
import { mockDiscoveryService } from './discovery.mock';

export type DataSource = 'mock' | 'api';

export interface DiscoveryService {
  getInterview(projectId: string): Promise<ApiResponse<InterviewState>>;
  sendInterview(projectId: string, body: InterviewRequest): Promise<ApiResponse<InterviewTurnResult>>;
  getProblem(projectId: string): Promise<ApiResponse<ProblemStatement>>;
  updateProblem(projectId: string, patch: ProblemPatch): Promise<ApiResponse<ProblemStatement>>;
  approveProblem(projectId: string): Promise<ApiResponse<ProblemStatement>>;
  getProblemVersions(projectId: string): Promise<ApiResponse<ProblemVersion[]>>;
  getFeasibility(projectId: string, options?: FeasibilityOptions): Promise<ApiResponse<FeasibilityResult>>;
  getReport(projectId: string, locale: Locale): Promise<ApiResponse<DiagnosticReport>>;
  getReportEvidence(projectId: string, locale: Locale): Promise<ApiResponse<ReportEvidence>>;
  generateReport(projectId: string, locale: Locale): Promise<ApiResponse<DiagnosticReport>>;
  approveReport(projectId: string, locale: Locale): Promise<ApiResponse<DiagnosticReport>>;
}

export function discoveryDataSource(): DataSource {
  const value = process.env.NEXT_PUBLIC_DATA_SOURCE_DISCOVERY ?? process.env.NEXT_PUBLIC_DATA_SOURCE ?? 'mock';
  return value === 'api' ? 'api' : 'mock';
}

export function getDiscoveryService(): DiscoveryService {
  return discoveryDataSource() === 'api' ? apiDiscoveryService : mockDiscoveryService;
}
