import type { DiscoveryStage, Project, ProjectStatus, StageState } from '@/contracts/project';

export const STAGE_ORDER: DiscoveryStage[] = ['interview', 'problem', 'data', 'quality', 'cleaning', 'integration', 'feasibility', 'report'];

const STATUS_ORDER: ProjectStatus[] = ['draft', 'interviewing', 'problem_approved', 'data_preparation', 'feasibility', 'reporting', 'completed'];

export function freshStages(): Record<DiscoveryStage, StageState> {
  return {
    interview: 'not_started',
    problem: 'not_started',
    data: 'not_started',
    quality: 'not_started',
    cleaning: 'not_started',
    integration: 'not_started',
    feasibility: 'not_started',
    report: 'not_started',
  };
}

export function afterProjectCreated(project: Pick<Project, 'stages'>): Partial<Project> {
  return {
    status: 'interviewing',
    currentStage: 'interview',
    stages: { ...(project.stages ?? freshStages()), interview: 'in_progress' },
  };
}

export function afterInterviewFinished(project: Pick<Project, 'stages'>): Partial<Project> {
  return {
    stages: { ...project.stages, interview: 'done', problem: project.stages.problem === 'done' ? 'done' : 'in_progress' },
  };
}

export function afterProblemApproved(project: Pick<Project, 'status' | 'currentStage' | 'stages'>): Partial<Project> {
  const laterStatus = STATUS_ORDER.indexOf(project.status) > STATUS_ORDER.indexOf('problem_approved');
  const currentIndex = STAGE_ORDER.indexOf(project.currentStage);
  return {
    status: laterStatus ? project.status : 'problem_approved',
    currentStage: currentIndex > STAGE_ORDER.indexOf('problem') ? project.currentStage : 'data',
    stages: { ...project.stages, interview: 'done', problem: 'done' },
  };
}

export function afterFeasibilityAssessed(project: Pick<Project, 'status' | 'currentStage' | 'stages'>): Partial<Project> {
  const laterStatus = STATUS_ORDER.indexOf(project.status) > STATUS_ORDER.indexOf('feasibility');
  const currentIndex = STAGE_ORDER.indexOf(project.currentStage);
  return {
    status: laterStatus ? project.status : 'feasibility',
    currentStage: currentIndex > STAGE_ORDER.indexOf('feasibility') ? project.currentStage : 'feasibility',
    stages: { ...project.stages, feasibility: 'done' },
  };
}

export function afterReportWritten(project: Pick<Project, 'status' | 'currentStage' | 'stages'>): Partial<Project> {
  const laterStatus = STATUS_ORDER.indexOf(project.status) > STATUS_ORDER.indexOf('reporting');
  return {
    status: laterStatus ? project.status : 'reporting',
    currentStage: 'report',
    stages: { ...project.stages, report: 'in_progress' },
  };
}

export function afterReportApproved(project: Pick<Project, 'stages'>): Partial<Project> {
  return { status: 'completed', currentStage: 'report', stages: { ...project.stages, report: 'done' } };
}

export function afterProblemEditedPostApproval(project: Pick<Project, 'stages'>): Partial<Project> {
  const stages = { ...project.stages, problem: 'needs_review' as StageState };
  for (const stage of STAGE_ORDER.slice(STAGE_ORDER.indexOf('problem') + 1)) {
    if (stages[stage] === 'done' || stages[stage] === 'in_progress') stages[stage] = 'needs_review';
  }
  return { currentStage: 'problem', stages };
}
