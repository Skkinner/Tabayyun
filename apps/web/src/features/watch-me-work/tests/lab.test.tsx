/**
 * WBS 4.6.2 acceptance (lab): script shown read-only with download; sample files listed; run →
 * logs + comparison; failed run → retry; approve only after a pass, then results; reject is
 * recorded; measured/simulated shown apart from the estimate; EN + AR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import { LabView } from '../components/lab/LabView';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const push = vi.fn();
vi.mock('next/navigation', () => ({ useRouter: () => ({ push }) }));

const WAIT = { timeout: 5000 };
const L = en.lab;

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

async function withScript(id = 'wf_demo_b') {
  await svc.getOpportunities(id); // analysed → automation_proposed
  const s = await svc.generateScript(id);
  if (!s.ok) throw new Error('no script');
  return s.data;
}

beforeEach(() => {
  resetWmwMock();
  push.mockReset();
});
afterEach(cleanup);

describe('LabView', () => {
  it('shows the script, libraries, sample files and the simulated banner', async () => {
    const script = await withScript();
    wrap(<LabView workflowId="wf_demo_b" />);
    expect(await screen.findByText(script.entryPoint, {}, WAIT)).toBeTruthy();
    expect(screen.getByText(/import pdfplumber/)).toBeTruthy();
    expect(screen.getAllByText('openpyxl').length).toBeGreaterThan(0);
    expect(screen.getByText('INV-1001.pdf')).toBeTruthy();
    expect(screen.getByText('expected.xlsx')).toBeTruthy();
    expect(screen.getByText(L.banner.simulatedTitle)).toBeTruthy();
    expect(screen.getByText(L.notRunYet)).toBeTruthy();
    expect(screen.getByRole('button', { name: L.decision.approve })).toHaveProperty('disabled', true);
  });

  it('downloads the script as a file without running it', async () => {
    await withScript();
    const create = vi.fn(() => 'blob:x');
    const revoke = vi.fn();
    Object.assign(URL, { createObjectURL: create, revokeObjectURL: revoke });
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    wrap(<LabView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: L.code.download }, WAIT));
    expect(create).toHaveBeenCalledTimes(1);
    expect(click).toHaveBeenCalledTimes(1);
    expect(revoke).toHaveBeenCalledWith('blob:x');
    click.mockRestore();
  });

  it('run 1 fails with logs and a retry, run 2 passes, then approve opens results', async () => {
    await withScript();
    wrap(<LabView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: L.run.run }, WAIT));

    expect(await screen.findByText(L.compare.failed, {}, WAIT)).toBeTruthy();
    expect(screen.getByText(/SKIPPED INV-1007.pdf/)).toBeTruthy();
    expect(screen.getByText(/Dates were written in Hijri/)).toBeTruthy();
    expect(screen.getAllByText(L.compare.simulated).length).toBeGreaterThan(1); // header badge + comparison
    expect(screen.getByRole('button', { name: L.decision.approve })).toHaveProperty('disabled', true);
    const w = await svc.getWorkflow('wf_demo_b');
    expect(w.ok && w.data.status).toBe('testing');

    fireEvent.click(screen.getByRole('button', { name: L.run.retry }));
    expect(await screen.findByText(L.compare.passed, {}, WAIT)).toBeTruthy();
    expect(screen.getByText(/faster on this batch/)).toBeTruthy();

    fireEvent.change(screen.getByLabelText(L.decision.note), { target: { value: 'Checked all 10 rows' } });
    fireEvent.click(screen.getByRole('button', { name: L.decision.approve }));
    await waitFor(() => expect(push).toHaveBeenCalledWith('/automations/wf_demo_b/results'), WAIT);
    const lab = await svc.getLab('wf_demo_b');
    expect(lab.ok && lab.data.history.map((h) => [h.decision, h.note])).toEqual([['approved', 'Checked all 10 rows']]);
  }, 15000);

  it('records a rejection and locks the decision', async () => {
    await withScript();
    wrap(<LabView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: L.decision.reject }, WAIT));
    expect(await screen.findByText(L.decision.rejectedAlready, {}, WAIT)).toBeTruthy();
    expect(screen.queryByRole('button', { name: L.decision.approve })).toBeNull();
    expect(screen.getByRole('button', { name: L.run.run })).toHaveProperty('disabled', true);
    const w = await svc.getWorkflow('wf_demo_b');
    expect(w.ok && w.data.status).toBe('rejected');
  });

  it('offers to generate a script when there is none, and asks for samples when missing', async () => {
    wrap(<LabView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: L.noScript.generate }, WAIT));
    expect(await screen.findByRole('button', { name: L.run.run }, WAIT)).toBeTruthy();
    cleanup();

    await svc.updateWorkflow('wf_weekly_report', { steps: [] });
    wrap(<LabView workflowId="wf_weekly_report" />);
    expect(await screen.findByText(L.noScript.noSteps, {}, WAIT)).toBeTruthy();
    cleanup();

    await withScript('wf_weekly_report').catch(() => undefined);
    await svc.generateScript('wf_weekly_report');
    wrap(<LabView workflowId="wf_weekly_report" />);
    expect(await screen.findByText(L.samples.none, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('button', { name: L.run.run })).toHaveProperty('disabled', true);
  }, 15000);

  it('shows an error for an unknown workflow', async () => {
    wrap(<LabView workflowId="wf_nope" />);
    expect(await screen.findByText(en.errors.NOT_FOUND, {}, WAIT)).toBeTruthy();
  });

  it('renders in Arabic with the code left-to-right', async () => {
    await withScript();
    wrap(<LabView workflowId="wf_demo_b" />, 'ar');
    expect(await screen.findByRole('button', { name: ar.lab.run.run }, WAIT)).toBeTruthy();
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain(ar.lab.heading);
    expect(screen.getByLabelText(/^السكربت /).getAttribute('dir')).toBe('ltr');
  });

  it('writes a desktop script for download only, with the local-run warning (WBS 4.6.5)', async () => {
    const D = L.desktop;
    const create = vi.fn(() => 'blob:x');
    Object.assign(URL, { createObjectURL: create, revokeObjectURL: vi.fn() });
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {});
    wrap(<LabView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: D.generate }, WAIT));
    expect(await screen.findByText(D.warningTitle, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('note').textContent).toContain(D.notTested);
    expect(screen.getByText(/RUN ON YOUR OWN COMPUTER ONLY/)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /invoice_routine_desktop\.py/ }));
    expect(click).toHaveBeenCalledOnce();
    const blob = (create.mock.calls[0] as unknown as [Blob])[0];
    expect(await blob.text()).toMatch(/^# TALI'A DESKTOP SCRIPT/);
    // download only: it did not become the lab script, so nothing can send it to the sandbox
    const lab = await svc.getLab('wf_demo_b');
    expect(lab.ok && lab.data.script).toBeFalsy();
    click.mockRestore();
  });

  it('shows the desktop panel in Arabic', async () => {
    await withScript();
    wrap(<LabView workflowId="wf_demo_b" />, 'ar');
    fireEvent.click(await screen.findByRole('button', { name: ar.lab.desktop.generate }, WAIT));
    expect(await screen.findByText(ar.lab.desktop.warningTitle, {}, WAIT)).toBeTruthy();
  });
  it('marks the script out of date after the inputs change, and blocks run and approve', async () => {
    await withScript();
    await svc.saveInputs({ workflowId: 'wf_demo_b', modes: ['text'], privacyAcknowledged: true, text: { description: 'Changed: I copy invoices into Excel every day.', tools: ['Excel'] } });
    wrap(<LabView workflowId="wf_demo_b" />);
    expect(await screen.findByText(L.stale.inputs_changed.title, {}, WAIT)).toBeTruthy();
    expect(screen.getByText(L.stale.inputs_changed.body)).toBeTruthy();
    expect(screen.getByRole('link', { name: L.stale.toAnalysis }).getAttribute('href')).toBe('/automations/wf_demo_b/analysis');
    expect(screen.getByRole('button', { name: L.run.run })).toHaveProperty('disabled', true);
    expect(screen.queryByRole('button', { name: L.decision.approve })).toBeNull();
    expect(screen.getByText(L.stale.decision)).toBeTruthy();
  });

  it('shows the out-of-date notice in Arabic', async () => {
    await withScript();
    await svc.saveInputs({ workflowId: 'wf_demo_b', modes: ['text'], privacyAcknowledged: true, text: { description: 'تغيّرت المدخلات: أنسخ الفواتير إلى Excel كل يوم.', tools: ['Excel'] } });
    wrap(<LabView workflowId="wf_demo_b" />, 'ar');
    expect(await screen.findByText(ar.lab.stale.inputs_changed.title, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('link', { name: ar.lab.stale.toAnalysis })).toBeTruthy();
  });
});
