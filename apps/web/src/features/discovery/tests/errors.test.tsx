import './reset-storage';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { FeasibilityScreen } from '../components/feasibility/FeasibilityScreen';
import { InterviewScreen } from '../components/interview/InterviewScreen';
import { errorKey } from '../hooks/errors';
import { apiFetch, TIMEOUT_MS } from '../services/discovery.api';
import { mockDiscoveryService } from '../services/discovery.mock';
import { renderWithIntl } from './render';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn(), refresh: vi.fn() }) }));

const AI_DOWN = { code: 'UNKNOWN' as const, message: 'The AI service did not answer.', details: { retry: true, ai: true } };

afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

function hangingFetch() {
  return vi.fn(
    (url: string, init?: RequestInit) =>
      new Promise<Response>((resolve, reject) => {
        void url;
        init?.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')));
      }),
  );
}

describe('Error messages (5.2.1)', () => {
  it('maps every failure to a clear message key', () => {
    expect(errorKey({ code: 'UNKNOWN', message: '', details: { network: true } })).toBe('common.networkError');
    expect(errorKey({ code: 'UNKNOWN', message: '', details: { timeout: true } })).toBe('common.timeoutError');
    expect(errorKey(AI_DOWN)).toBe('common.aiError');
    expect(errorKey({ code: 'VALIDATION', message: '', details: { conflict: true } })).toBe('common.conflictError');
    expect(errorKey({ code: 'VALIDATION', message: '', details: { missing: ['decisionMaker'] } })).toBe('common.missingMandatory');
    expect(errorKey({ code: 'NOT_FOUND', message: '' })).toBe('common.notFound');
    expect(errorKey({ code: 'UNKNOWN', message: '', details: { retry: true } })).toBe('common.unknownError');
    expect(errorKey(null)).toBe('common.unknownError');
  });

  it('stops waiting after the timeout and says so', async () => {
    vi.useFakeTimers();
    vi.stubGlobal('fetch', hangingFetch());
    const pending = apiFetch('/api/projects/p1/problem');
    await vi.advanceTimersByTimeAsync(TIMEOUT_MS.standard + 1);
    expect(await pending).toMatchObject({ ok: false, error: { code: 'UNKNOWN', details: { retry: true, timeout: true } } });
  });

  it('gives slow calls more time than ordinary reads', () => {
    expect(TIMEOUT_MS.interview).toBeGreaterThan(TIMEOUT_MS.standard);
    expect(TIMEOUT_MS.report).toBeGreaterThan(TIMEOUT_MS.interview);
    expect(TIMEOUT_MS.feasibility).toBeGreaterThan(TIMEOUT_MS.report);
  });

  it('shows a clear retry when the AI fails on the first interview question', async () => {
    const real = mockDiscoveryService.sendInterview;
    const send = vi.spyOn(mockDiscoveryService, 'sendInterview');
    send.mockResolvedValueOnce({ ok: false, error: AI_DOWN, requestId: 'r' });
    send.mockImplementation(real);
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />);
    const alert = await screen.findByRole('alert');
    expect(alert).toHaveTextContent('The AI service did not answer. Please try again.');
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }));
    await waitFor(() => expect(send).toHaveBeenCalledTimes(2));
    expect(await screen.findByText(/What business problem do you want to solve/)).toBeInTheDocument();
  });

  it('shows the AI failure in Arabic', async () => {
    vi.spyOn(mockDiscoveryService, 'sendInterview').mockResolvedValue({ ok: false, error: AI_DOWN, requestId: 'r' });
    renderWithIntl(<InterviewScreen projectId="proj_demo_a" />, 'ar');
    expect(await screen.findByRole('alert')).toHaveTextContent('لم تستجب خدمة الذكاء الاصطناعي. حاول مرة أخرى.');
    expect(screen.getByRole('button', { name: 'إعادة المحاولة' })).toBeInTheDocument();
  });

  it('shows a timeout on feasibility with a retry', async () => {
    vi.spyOn(mockDiscoveryService, 'getFeasibility').mockResolvedValueOnce({
      ok: false,
      error: { code: 'UNKNOWN', message: 'Request timed out', details: { retry: true, timeout: true } },
      requestId: 'client',
    });
    renderWithIntl(<FeasibilityScreen projectId="proj_demo_a" />);
    expect(await screen.findByRole('alert')).toHaveTextContent('The server took too long to answer. Please try again.');
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }));
    expect(await screen.findByTestId('feasibility-decision')).toBeInTheDocument();
  });
});
