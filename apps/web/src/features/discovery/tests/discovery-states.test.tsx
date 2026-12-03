import './reset-storage';
import { screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { InterviewScreen } from '../components/interview/InterviewScreen';
import { ProblemScreen } from '../components/problem/ProblemScreen';
import { mockDiscoveryService } from '../services/discovery.mock';
import { renderWithIntl } from './render';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }) }));

describe('discovery page states', () => {
  afterEach(() => vi.restoreAllMocks());

  it('shows a loading skeleton first', () => {
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />);
    expect(screen.getByRole('status')).toHaveAttribute('aria-busy', 'true');
  });

  it('shows an empty state with one action before the interview', async () => {
    renderWithIntl(<ProblemScreen projectId="proj_nothing" />);
    expect(await screen.findByText('No problem statement yet')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Go to the interview' })).toHaveAttribute('href', '/projects/proj_nothing/interview');
  });

  it('shows an error with retry when the interview cannot load', async () => {
    vi.spyOn(mockDiscoveryService, 'getInterview').mockResolvedValueOnce({
      ok: false,
      error: { code: 'UNKNOWN', message: 'Network error', details: { retry: true, network: true } },
      requestId: 'client',
    });
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server');
    expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument();
  });

  it('shows the error state in Arabic', async () => {
    vi.spyOn(mockDiscoveryService, 'getProblem').mockResolvedValueOnce({
      ok: false,
      error: { code: 'UNKNOWN', message: 'boom', details: { retry: true } },
      requestId: 'client',
    });
    renderWithIntl(<ProblemScreen projectId="proj_demo_a" />, 'ar');
    expect(await screen.findByRole('alert')).toHaveTextContent('حدث خطأ');
  });
});
