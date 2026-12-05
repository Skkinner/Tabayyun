import type { DataOrigin, ID, Locale } from '@/contracts/common';
import type { InterviewMessage, ProblemStatement, ProblemStatementFields } from '@/contracts/discovery';

export type DiscoveryOrigin = DataOrigin | 'ai';
export type FieldName = keyof ProblemStatementFields;
export type InterviewAction = 'start' | 'answer' | 'finish';
export type FeasibilityScenario = 'go' | 'no_go' | 'needs_more_data';

export interface FeasibilityOptions {
  scenario?: FeasibilityScenario;
  locale?: Locale;
  refresh?: boolean;
}

export interface ProjectContext {
  id: ID;
  name?: string;
  organization?: string;
  industry?: string;
  initialProblem?: string;
  desiredOutcome?: string;
  notes?: string;
  demo?: 'A' | 'C';
}

export interface InterviewRequest {
  action: InterviewAction;
  text?: string;
  locale: Locale;
  project?: ProjectContext;
}

export interface InterviewProgress {
  filled: number;
  required: number;
  missing: FieldName[];
  userTurns: number;
  maxTurns: number;
}

export interface InterviewTurnResult {
  reply: InterviewMessage;
  problem: ProblemStatement;
  userMessage?: InterviewMessage | null;
  progress: InterviewProgress;
  finished: boolean;
}

export interface InterviewState {
  messages: InterviewMessage[];
  problem?: ProblemStatement | null;
  progress: InterviewProgress;
  finished: boolean;
}

export type ProblemContent = ProblemStatementFields &
  Pick<ProblemStatement, 'summary' | 'assumptions' | 'missingInformation' | 'initialRecommendation'>;

export type ProblemPatch = Partial<ProblemContent> & { version?: number };

export interface ProblemVersion {
  version: number;
  status: ProblemStatement['status'];
  approvedAt?: string | null;
  updatedAt: string;
  origin: DiscoveryOrigin;
}

export type EvidenceKind = 'problem' | 'data' | 'feasibility' | 'model' | 'quality' | 'cleaning' | 'integration' | 'governance';

export interface EvidenceItem {
  id: string;
  kind: EvidenceKind;
  label: string;
  value: string;
  source: string;
}

export interface GroundingResult {
  passed: boolean;
  numbersChecked: number;
  groundedCount: number;
  ungrounded: string[];
  unknownRefs: string[];
  sectionsWithoutEvidence: string[];
}

export interface ReportEvidence {
  projectId: ID;
  locale: Locale;
  items: EvidenceItem[];
  grounding: GroundingResult;
}

