import './reset-storage';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import { ProblemScreen } from '../components/problem/ProblemScreen';
import { DEMO_PROJECTS, SCRIPT } from '../mocks';
import { memoryProjectRepository } from '../services/project-repository';
import { mockSendInterview, mockUpdateProblem } from '../services/scripted-interviewer';
import { renderWithIntl } from './render';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }) }));

function completeDemoA() {
  const project = DEMO_PROJECTS[0];
  mockSendInterview(project.id, { action: 'start', locale: 'en', project: { ...project } });
  for (const question of SCRIPT.questions) {
    mockSendInterview(project.id, { action: 'answer', text: question.suggestions.A!.en[0], locale: 'en' });
  }
}

function field(name: string) {
  return document.querySelector(`[data-field="problem-${name}"]`) as HTMLElement;
}

async function editText(name: string, label: string, value: string) {
  await userEvent.click(screen.getByRole('button', { name: `Edit ${label}` }));
  const input = within(field(name)).getByLabelText(label);
  await userEvent.clear(input);
  await userEvent.type(input, value);
  await userEvent.click(within(field(name)).getByRole('button', { name: 'Save changes' }));
}

describe('ProblemScreen', () => {
  it('approves the statement and opens the data stage', async () => {
    completeDemoA();
    await memoryProjectRepository.list();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    expect(await screen.findByText('The number of ER visits per hospital per shift, 14 days ahead')).toBeInTheDocument();
    expect(screen.getByTestId('problem-status')).toHaveTextContent('Draft');
    await userEvent.click(screen.getByRole('button', { name: 'Approve problem statement' }));
    expect(await screen.findByText('Problem statement approved · v1')).toBeInTheDocument();
    expect(screen.getByTestId('problem-status')).toHaveTextContent('Approved');
    expect(screen.getByRole('link', { name: 'Continue to data' })).toHaveAttribute('href', '/projects/proj_demo_a/data');
    await waitFor(async () => {
      const project = await memoryProjectRepository.get('proj_demo_a');
      expect(project?.status).toBe('problem_approved');
      expect(project?.currentStage).toBe('data');
    });
  });

  it('edits one field inline before approval without a new version', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    await screen.findByTestId('problem-status');
    await editText('decisionMaker', 'Decision maker', 'Operations director');
    expect(await screen.findByText('Saved as version 1.')).toBeInTheDocument();
    expect(within(field('decisionMaker')).getByText('Operations director')).toBeInTheDocument();
    expect(screen.getAllByText('Edited by you').length).toBeGreaterThan(0);
  });

  it('blocks approval while a field is open and when mandatory fields are empty', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    await screen.findByTestId('problem-status');
    await userEvent.click(screen.getByRole('button', { name: 'Edit Decision maker' }));
    expect(screen.getByText('Save or cancel the field you are editing before approving.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Approve problem statement' })).toBeDisabled();
    const input = within(field('decisionMaker')).getByLabelText('Decision maker');
    await userEvent.clear(input);
    await userEvent.click(within(field('decisionMaker')).getByRole('button', { name: 'Save changes' }));
    expect(await screen.findByText('Fill these before approving: Decision maker.')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Approve problem statement' })).toBeDisabled();
  });

  it('editing after approval asks to confirm, creates version 2 and flags later stages', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    await userEvent.click(await screen.findByRole('button', { name: 'Approve problem statement' }));
    await screen.findByText('Problem statement approved · v1');
    await memoryProjectRepository.update('proj_demo_a', {
      stages: { interview: 'done', problem: 'done', data: 'done', quality: 'not_started', cleaning: 'not_started', integration: 'not_started', feasibility: 'not_started', report: 'not_started' },
    });
    await userEvent.click(screen.getByRole('button', { name: 'Edit Constraints' }));
    await userEvent.type(screen.getByLabelText('Constraints: Add an item…'), 'Reports in Arabic and English{Enter}');
    await userEvent.click(within(field('constraints')).getByRole('button', { name: 'Save changes' }));
    expect(screen.getByRole('alertdialog')).toHaveTextContent('Create version 2?');
    await userEvent.click(screen.getByRole('button', { name: 'Create new version' }));
    expect(await screen.findByText('Saved as version 2.')).toBeInTheDocument();
    expect(screen.getByTestId('problem-status')).toHaveTextContent('Needs review');
    expect(screen.getByTestId('problem-version')).toHaveTextContent('Version 2');
    expect(within(field('constraints')).getByText('Reports in Arabic and English')).toBeInTheDocument();
    await waitFor(async () => {
      const project = await memoryProjectRepository.get('proj_demo_a');
      expect(project?.stages.problem).toBe('needs_review');
      expect(project?.stages.data).toBe('needs_review');
    });
  });

  it('cancelling the confirmation keeps version 1', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    await userEvent.click(await screen.findByRole('button', { name: 'Approve problem statement' }));
    await screen.findByText('Problem statement approved · v1');
    await editText('decisionMaker', 'Decision maker', 'Someone else');
    await userEvent.click(within(screen.getByRole('alertdialog')).getByRole('button', { name: 'Cancel' }));
    expect(screen.queryByRole('alertdialog')).not.toBeInTheDocument();
    expect(screen.getByTestId('problem-version')).toHaveTextContent('Version 1');
  });

  it('shows the newer version when someone else saved first', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    await screen.findByTestId('problem-status');
    await userEvent.click(screen.getByRole('button', { name: 'Approve problem statement' }));
    await screen.findByText('Problem statement approved · v1');
    mockUpdateProblem('proj_demo_a', { version: 1, decisionMaker: 'Changed in another tab' });
    await editText('currentProcess', 'Current process', 'New process text');
    await userEvent.click(screen.getByRole('button', { name: 'Create new version' }));
    expect(await screen.findByText(/Someone saved a newer version/)).toBeInTheDocument();
    expect(screen.getByTestId('problem-version')).toHaveTextContent('Version 2');
    expect(within(field('decisionMaker')).getByText('Changed in another tab')).toBeInTheDocument();
  });

  it('renders in Arabic', async () => {
    completeDemoA();
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />, 'ar');
    expect(await screen.findByRole('button', { name: 'اعتماد تعريف المشكلة' })).toBeInTheDocument();
    expect(screen.getAllByText('الهدف من العمل').length).toBeGreaterThan(0);
  });
});
