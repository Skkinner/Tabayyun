import './reset-storage';
import { describe, expect, it } from 'vitest';
import type { Project } from '@/contracts/project';
import { afterProblemApproved, afterProblemEditedPostApproval, afterProjectCreated, freshStages } from '../lib/project-stages';

const base: Project = {
  id: 'p1',
  name: 'x',
  organization: 'y',
  industry: 'healthcare',
  initialProblem: 'z',
  desiredOutcome: 'w',
  status: 'draft',
  currentStage: 'interview',
  stages: freshStages(),
  createdAt: '',
  updatedAt: '',
};

describe('project stage helpers', () => {
  it('marks a new project as interviewing', () => {
    const patch = afterProjectCreated(base);
    expect(patch.status).toBe('interviewing');
    expect(patch.stages?.interview).toBe('in_progress');
  });

  it('opens the data stage after approval', () => {
    const patch = afterProblemApproved({ ...base, status: 'interviewing' });
    expect(patch.status).toBe('problem_approved');
    expect(patch.currentStage).toBe('data');
    expect(patch.stages?.problem).toBe('done');
  });

  it('does not move a later project backwards on re-approval', () => {
    const patch = afterProblemApproved({ ...base, status: 'feasibility', currentStage: 'feasibility' });
    expect(patch.status).toBe('feasibility');
    expect(patch.currentStage).toBe('feasibility');
  });

  it('flags later stages after editing an approved statement', () => {
    const stages = { ...freshStages(), interview: 'done', problem: 'done', data: 'done', quality: 'in_progress' } as Project['stages'];
    const patch = afterProblemEditedPostApproval({ stages });
    expect(patch.stages?.problem).toBe('needs_review');
    expect(patch.stages?.data).toBe('needs_review');
    expect(patch.stages?.quality).toBe('needs_review');
    expect(patch.stages?.report).toBe('not_started');
    expect(patch.currentStage).toBe('problem');
  });
});
