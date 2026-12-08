/**
 * WBS 5.4.1 — long-running analysis shows progress from the platform event stream: only this
 * run's workflow_analysis events count, the bar follows their progress, the server's English step
 * text stays out of the Arabic UI, and the analysis page shows the bar while it analyses.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { clearAgentEvents, emitAgentEvent } from '@/lib/agent-events';
import { AnalysisProgress } from '../components/analysis/AnalysisProgress';
import { AnalysisView } from '../components/analysis/AnalysisView';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }));

const P = en.analysis.progress;
const WAIT = { timeout: 4000 };

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

const step = (workflowId: string, action: string, progress: number, agent: 'workflow_analysis' | 'automation' = 'workflow_analysis') =>
  act(() => emitAgentEvent({ agent, scope: { workflowId }, action, status: 'succeeded', progress, simulated: true }));

const bar = () => screen.getByRole('progressbar', { name: P.label });

beforeEach(() => {
  clearAgentEvents();
  resetWmwMock();
});
afterEach(() => {
  cleanup();
  vi.useRealTimers();
});

describe('AnalysisProgress', () => {
  it('starts empty, then follows this run’s events only', () => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date('2026-12-06T10:00:00Z'));
    step('wf_1', 'Analysis finished', 1); // an earlier run
    vi.setSystemTime(new Date('2026-12-06T10:05:00Z'));
    wrap(<AnalysisProgress workflowId="wf_1" since={Date.now()} />);
    expect(bar().getAttribute('aria-valuenow')).toBe('0');
    expect(screen.getByText(P.waiting)).toBeTruthy();

    step('wf_1', 'Read the description', 0.3);
    step('wf_2', 'Other workflow', 0.9);
    step('wf_1', 'Wrote a script', 0.95, 'automation');
    expect(bar().getAttribute('aria-valuenow')).toBe('30');
    expect(screen.getByText('1 stage done · 30%')).toBeTruthy();
    expect(screen.getByTestId('analysis-progress-step').textContent).toBe('Read the description');

    step('wf_1', 'Combined evidence into 6 steps', 0.8);
    expect(bar().getAttribute('aria-valuenow')).toBe('80');
    expect(screen.getByText('2 stages done · 80%')).toBeTruthy();
  });

  it('keeps the server’s English step text out of the Arabic UI', () => {
    wrap(<AnalysisProgress workflowId="wf_1" since={Date.now()} />, 'ar');
    step('wf_1', 'Read the description', 0.3);
    step('wf_1', 'Read the recording', 0.6);
    expect(screen.getByRole('progressbar', { name: ar.analysis.progress.label }).getAttribute('aria-valuenow')).toBe('60');
    expect(screen.getByText('اكتملت مرحلتان · 60%')).toBeTruthy();
    expect(screen.queryByText('Read the recording')).toBeNull();
  });
});

describe('AnalysisView', () => {
  it('shows the progress bar while it analyses', async () => {
    await svc.saveInputs({
      workflowId: 'wf_weekly_report',
      modes: ['text'],
      privacyAcknowledged: true,
      text: { description: 'Every Thursday I export attendance from the HR portal and build a weekly report in Excel.', tools: ['Excel'] },
    });
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    expect(await screen.findByRole('progressbar', { name: P.label }, WAIT)).toBeTruthy();
    expect(await screen.findByTestId('analysis-progress-step', {}, WAIT)).toBeTruthy();
    expect(await screen.findByTestId('combination', {}, WAIT)).toBeTruthy(); // finished
  });
});
