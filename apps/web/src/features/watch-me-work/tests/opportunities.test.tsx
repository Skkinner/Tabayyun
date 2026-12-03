/**
 * WBS 4.5.1 acceptance: formula exact (Demo B 4.17 h/week), estimates labelled, calculator
 * editable with validation, not-feasible state with recheck, Generate script → lab. EN + AR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { OpportunitiesView } from '../components/opportunities/OpportunitiesView';
import { parseCalc } from '../components/opportunities/SavingsCalculator';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const push = vi.fn();
vi.mock('next/navigation', () => ({ useRouter: () => ({ push }) }));

const WAIT = { timeout: 4000 };
const calc = en.opportunities.calculator.field;

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

beforeEach(() => {
  resetWmwMock();
  push.mockReset();
});
afterEach(cleanup);

describe('parseCalc', () => {
  it('accepts Arabic-Indic digits and rejects out-of-range values', () => {
    expect(parseCalc({ seconds: '٢٥', perDay: '120', days: '5', reductionPct: '0' }).values).toEqual({
      seconds: 25,
      perDay: 120,
      days: 5,
      reductionPct: 0,
    });
    const bad = parseCalc({ seconds: '0', perDay: 'x', days: '8', reductionPct: '120' });
    expect(bad.values).toBeNull();
    expect(Object.keys(bad.errors).sort()).toEqual(['days', 'perDay', 'reductionPct', 'seconds']);
  });
});

describe('OpportunitiesView', () => {
  it('shows Demo B: 4.17 h/week, labelled as an estimate, with tech and risks', async () => {
    wrap(<OpportunitiesView workflowId="wf_demo_b" />);
    const weekly = await screen.findByTestId('kpi-weekly', {}, WAIT);
    expect(weekly.textContent).toContain('4.17 h');
    expect(weekly.textContent).toContain('3.75 h saved');
    expect(screen.getByText(en.opportunities.chart.estimate)).toBeTruthy();
    expect(screen.getByText(en.opportunities.feasibility.high)).toBeTruthy();
    expect(screen.getByText('pdfplumber')).toBeTruthy();
    expect(screen.getByText(/Hijri dates/)).toBeTruthy();
    const w = await svc.getWorkflow('wf_demo_b');
    expect(w.ok && w.data.status).toBe('automation_proposed');
  });

  it('recalculates live from the calculator and blocks invalid numbers', async () => {
    wrap(<OpportunitiesView workflowId="wf_demo_b" />);
    await screen.findByTestId('kpi-weekly', {}, WAIT);
    fireEvent.change(screen.getByLabelText(calc.perDay), { target: { value: '60' } });
    expect(screen.getByTestId('kpi-weekly').textContent).toContain('2.08 h'); // 25 × 60 × 5 ÷ 3600
    expect(screen.getByText(en.opportunities.frequencyWillSave)).toBeTruthy();
    fireEvent.change(screen.getByLabelText(calc.days), { target: { value: '9' } });
    expect(screen.getByText(en.opportunities.calculator.error.days)).toBeTruthy();
    expect(screen.queryByTestId('kpi-weekly')).toBeNull();
    expect(screen.getByRole('button', { name: en.opportunities.generate })).toHaveProperty('disabled', true);
    fireEvent.click(screen.getByRole('button', { name: en.opportunities.calculator.reset }));
    expect(screen.getByTestId('kpi-weekly').textContent).toContain('4.17 h');
  });

  it('saves a changed frequency, generates the script and opens the lab', async () => {
    wrap(<OpportunitiesView workflowId="wf_demo_b" />);
    await screen.findByTestId('kpi-weekly', {}, WAIT);
    fireEvent.change(screen.getByLabelText(calc.perDay), { target: { value: '100' } });
    fireEvent.click(screen.getByRole('button', { name: en.opportunities.generate }));
    await waitFor(() => expect(push).toHaveBeenCalled(), WAIT);
    expect(push.mock.calls[0]?.[0]).toMatch(/^\/automations\/wf_demo_b\/test\?script=/);
    const w = await svc.getWorkflow('wf_demo_b');
    expect(w.ok && w.data.frequency.perDay).toBe(100);
  });

  it('shows the not-feasible state and rechecks after the numbers change', async () => {
    await svc.updateWorkflow('wf_demo_b', { frequency: { perDay: 1, workingDaysPerWeek: 1 } });
    wrap(<OpportunitiesView workflowId="wf_demo_b" />);
    expect(await screen.findByText(en.opportunities.notFeasible.title, {}, WAIT)).toBeTruthy();
    expect(screen.queryByRole('button', { name: en.opportunities.generate })).toBeNull();
    const recheck = screen.getByRole('button', { name: en.opportunities.recheck });
    expect(recheck).toHaveProperty('disabled', true);

    fireEvent.change(screen.getByLabelText(calc.perDay), { target: { value: '120' } });
    fireEvent.change(screen.getByLabelText(calc.days), { target: { value: '5' } });
    fireEvent.click(recheck);
    expect(await screen.findByRole('button', { name: en.opportunities.generate }, WAIT)).toBeTruthy();
    expect(screen.queryByText(en.opportunities.notFeasible.title)).toBeNull();
  });

  it('asks to analyse first when there are no steps', async () => {
    wrap(<OpportunitiesView workflowId="wf_permit_forms" />);
    expect(await screen.findByText(en.opportunities.empty.title, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('link', { name: en.opportunities.empty.action }).getAttribute('href')).toBe(
      '/automations/wf_permit_forms/analysis',
    );
  });

  it('renders in Arabic with Western digits', async () => {
    wrap(<OpportunitiesView workflowId="wf_demo_b" />, 'ar');
    const weekly = await screen.findByTestId('kpi-weekly', {}, WAIT);
    expect(weekly.textContent).toContain('4.17 ساعة');
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain(ar.opportunities.heading);
    expect(screen.getByRole('button', { name: ar.opportunities.generate })).toBeTruthy();
  });
});
