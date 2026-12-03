import './reset-storage';
import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { InterviewScreen } from '../components/interview/InterviewScreen';
import { SCRIPT } from '../mocks';
import { mockDiscoveryService } from '../services/discovery.mock';
import { memoryProjectRepository } from '../services/project-repository';
import { renderWithIntl } from './render';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }) }));

const questions = SCRIPT.questions;

async function answer(text: string) {
  const box = screen.getByLabelText(/Type your answer/);
  await userEvent.clear(box);
  await userEvent.type(box, text);
  await userEvent.click(screen.getByRole('button', { name: 'Send' }));
}

describe('InterviewScreen', () => {
  afterEach(() => vi.restoreAllMocks());

  it('starts with the first question and a Simulated badge', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    expect(await screen.findByText(questions[0].en)).toBeInTheDocument();
    expect(screen.getAllByText('Simulated').length).toBeGreaterThan(0);
    expect(screen.getByText('0 of 10 fields captured')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Use this answer/ })).toBeInTheDocument();
  });

  it('fills the composer from a suggestion and updates the live panel', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await userEvent.click(await screen.findByRole('button', { name: /Use this answer/ }));
    expect(screen.getByLabelText(/Type your answer/)).toHaveValue(questions[0].suggestions.A!.en[0]);
    await userEvent.click(screen.getByRole('button', { name: 'Send' }));
    expect(await screen.findByText(questions[1].en)).toBeInTheDocument();
    const panel = screen.getByRole('complementary', { name: 'Live problem statement' });
    expect(within(panel).getByText('We want a dashboard to manage emergency departments during Hajj')).toBeInTheDocument();
    expect(panel.querySelector('[data-field="businessObjective"]')).toHaveAttribute('data-highlighted', 'true');
    expect(screen.getByText('2 of 10 fields captured')).toBeInTheDocument();
  });

  it('lists missing fields while the interview is incomplete', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await screen.findByText(questions[0].en);
    const missing = screen.getByRole('region', { name: 'Missing information' });
    expect(within(missing).getByText('Target variable')).toBeInTheDocument();
  });

  it('runs Demo A to the summary and links to the review', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await screen.findByText(questions[0].en);
    for (const question of questions) await answer(question.suggestions.A!.en[0]);
    expect(await screen.findByRole('link', { name: 'Review problem statement' })).toHaveAttribute('href', '/projects/proj_demo_a/problem');
    expect(screen.getByText('10 of 10 fields captured')).toBeInTheDocument();
    expect(screen.getByText('All required fields are captured.')).toBeInTheDocument();
    await waitFor(async () => expect((await memoryProjectRepository.get('proj_demo_a'))?.stages.interview).toBe('done'));
  });

  it('resumes the conversation after a reload', async () => {
    const first = renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await screen.findByText(questions[0].en);
    await answer(questions[0].suggestions.A!.en[0]);
    await screen.findByText(questions[1].en);
    first.unmount();
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    expect(await screen.findByText(questions[1].en)).toBeInTheDocument();
    expect(screen.getByText(questions[0].suggestions.A!.en[0])).toBeInTheDocument();
    expect(screen.getByText('2 of 10 fields captured')).toBeInTheDocument();
  });

  it('works in Arabic', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_c" />, 'ar');
    expect(await screen.findByText(questions[0].ar)).toBeInTheDocument();
    expect(screen.getAllByText('محاكاة').length).toBeGreaterThan(0);
    await userEvent.click(screen.getByRole('button', { name: /استخدم هذه الإجابة/ }));
    await userEvent.click(screen.getByRole('button', { name: 'إرسال' }));
    expect(await screen.findByText(questions[1].ar)).toBeInTheDocument();
  });

  it('shows a retry when the AI call fails, keeps the typed answer and does not duplicate it', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await screen.findByText(questions[0].en);
    const spy = vi.spyOn(mockDiscoveryService, 'sendInterview').mockResolvedValueOnce({
      ok: false,
      error: { code: 'UNKNOWN', message: 'timeout', details: { retry: true } },
      requestId: 'mock_1',
    });
    const typed = 'We need to plan ER shifts better during Hajj.';
    await answer(typed);
    expect(await screen.findByRole('alert')).toHaveTextContent('Something went wrong');
    expect(screen.getByLabelText(/Type your answer/)).toHaveValue(typed);
    expect(screen.queryAllByText(typed, { selector: 'p' })).toHaveLength(0);
    spy.mockRestore();
    await userEvent.click(screen.getByRole('button', { name: 'Try again' }));
    expect(await screen.findByText(questions[1].en)).toBeInTheDocument();
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(screen.getAllByText(typed, { selector: 'p' })).toHaveLength(1);
  });

  it('finishing early produces a summary with missing information', async () => {
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    await screen.findByText(questions[0].en);
    await answer(questions[0].suggestions.A!.en[0]);
    await screen.findByText(questions[1].en);
    await userEvent.click(screen.getByRole('button', { name: 'Finish interview' }));
    expect(await screen.findByText(/Still missing: /)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Finish interview' })).toBeDisabled();
  });
});
