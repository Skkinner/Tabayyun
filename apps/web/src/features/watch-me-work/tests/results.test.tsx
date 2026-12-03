/**
 * WBS 4.6.2 acceptance (results): estimated vs measured (simulated) shown apart; validation;
 * before/after; approval history; recommendations; downloads; pending state; EN + AR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import type { AutomationTestResult } from '@/contracts/watch-me-work';
import { ResultsView } from '../components/results/ResultsView';
import { recommendations, resultNumbers } from '../services/results';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }));

const WAIT = { timeout: 5000 };
const R = en.results;

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

/** Demo B through the lab: run 1 fails, run 2 passes, then the decision. */
async function decided(decision: 'approved' | 'rejected' = 'approved') {
  await svc.getOpportunities('wf_demo_b');
  const s = await svc.generateScript('wf_demo_b');
  if (!s.ok) throw new Error('no script');
  await svc.testScript(s.data.id);
  await svc.testScript(s.data.id);
  await svc.decideScript(s.data.id, decision, 'Checked 10 rows');
  return s.data;
}

const passed: AutomationTestResult = {
  id: 'run_x',
  scriptId: 'scr_x',
  status: 'passed',
  simulated: false,
  logs: [],
  manualDurationSec: 250,
  automatedDurationSec: 5,
  rowsCompared: 10,
  mismatches: 0,
};

beforeEach(() => resetWmwMock());
afterEach(cleanup);

describe('resultNumbers', () => {
  it('scales the test batch to the daily volume (Demo B: 50 → 1 min/day)', () => {
    const n = resultNumbers(passed, { perDay: 120, workingDaysPerWeek: 5 }, { weeklySavingsHours: 3.75 });
    expect(n.manualMinPerDay).toBe(50);
    expect(n.automatedMinPerDay).toBe(1);
    expect(n.measuredWeeklySavingsHours).toBe(4.08); // (25 − 0.5) × 120 × 5 ÷ 3600
    expect(n.estimatedWeeklySavingsHours).toBe(3.75);
    expect(n.matchRate).toBe(1);
  });

  it('recommends a real run when simulated and fixes when rows differ', () => {
    const keys = recommendations({ ...passed, simulated: true, mismatches: 2 }, ['Hijri dates']).map((r) => r.key);
    expect(keys).toEqual(['runReal', 'fixMismatches', 'copyFirst', 'risk', 'keepScript']);
  });
});

describe('ResultsView', () => {
  it('shows an approved automation with measured and estimated savings apart', async () => {
    const script = await decided();
    wrap(<ResultsView workflowId="wf_demo_b" />);
    expect((await screen.findByTestId('results-status', {}, WAIT)).textContent).toBe(en.status.approved);
    expect(screen.getByText('Script v1: 10 of 10 rows matched the expected output.')).toBeTruthy();
    expect(screen.getByTestId('duration-manual').textContent).toContain('50 min/day');
    expect(screen.getByTestId('duration-automated').textContent).toContain('1 min/day');
    expect(screen.getByTestId('duration-automated').textContent).toContain(R.duration.simulated);
    expect(screen.getByTestId('duration-validated').textContent).toContain('10/10');
    expect(screen.getByTestId('savings-estimated').textContent).toContain('3.75 h/week');
    expect(screen.getByTestId('savings-measured').textContent).toContain('4.08 h/week');
    expect(screen.getByText(R.savings.simulatedLabel)).toBeTruthy();
    expect(screen.getByText(`${script.entryPoint} does 6 steps automatically`)).toBeTruthy();
    expect(screen.getByText(R.next.runReal)).toBeTruthy();
    expect(screen.getByText(/Hijri dates are converted/)).toBeTruthy();
    expect(screen.getByText('“Checked 10 rows”')).toBeTruthy();
  });

  it('downloads the script and a results record', async () => {
    await decided();
    const create = vi.fn<(b: Blob) => string>(() => 'blob:x');
    Object.assign(URL, { createObjectURL: create, revokeObjectURL: vi.fn() });
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    wrap(<ResultsView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: R.downloads.results }, WAIT));
    const blob = create.mock.calls[0]![0];
    const report = JSON.parse(await blob.text());
    expect(report.test).toMatchObject({ status: 'passed', rowsCompared: 10, simulated: true });
    expect(report.automation.isEstimate).toBe(true);
    expect(report.approvals[0].decision).toBe('approved');
    fireEvent.click(screen.getByRole('button', { name: /^Script \(/ }));
    expect(click).toHaveBeenCalledTimes(2);
    click.mockRestore();
  });

  it('shows a rejected automation', async () => {
    await svc.getOpportunities('wf_demo_b');
    const s = await svc.generateScript('wf_demo_b');
    if (s.ok) await svc.decideScript(s.data.id, 'rejected');
    wrap(<ResultsView workflowId="wf_demo_b" />);
    expect((await screen.findByTestId('results-status', {}, WAIT)).textContent).toBe(en.status.rejected);
    expect(screen.getAllByText(R.history.rejected)).toHaveLength(2); // status + history
  });

  it('points back to the lab before a decision', async () => {
    wrap(<ResultsView workflowId="wf_demo_b" />);
    expect(await screen.findByText(R.pending.title, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('link', { name: R.pending.action }).getAttribute('href')).toBe('/automations/wf_demo_b/test');
  });

  it('renders in Arabic', async () => {
    await decided();
    wrap(<ResultsView workflowId="wf_demo_b" />, 'ar');
    expect((await screen.findByTestId('duration-manual', {}, WAIT)).textContent).toContain('50 دقيقة/يوم');
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain(ar.results.heading);
  });
});
