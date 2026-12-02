import { beforeEach, describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import type { WorkflowInput } from '@/contracts/watch-me-work';
import { NewWorkflowForm } from '../components/new/NewWorkflowForm';
import { WorkflowTable } from '../components/workspace/WorkflowTable';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import workflows from '../mocks/workflows.json';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

const TEXT = 'Every day I copy the invoice number, date and total from PDF invoices into Excel.';
const shots = (n: number) =>
  Array.from({ length: n }, (_, i) => ({ id: `shot-${i + 1}`, fileName: `${i + 1}.png`, mimeType: 'image/png' as const, sizeBytes: 10, order: i + 1 }));
const video = { fileName: 'r.mp4', mimeType: 'video/mp4' as const, sizeBytes: 10, durationSec: 302 };

describe('mock service', () => {
  beforeEach(() => resetWmwMock());

  it('lists the Demo B + 3 workflows as simulated', async () => {
    const r = await svc.listWorkflows();
    expect(r.ok && r.origin).toBe('simulated');
    expect(r.ok && r.data.length).toBe(4);
  });

  it('creates a draft workflow', async () => {
    const r = await svc.createWorkflow({ name: ' Invoice  entry ', category: 'data_entry', applications: [], frequency: { perDay: 10, workingDaysPerWeek: 5 } });
    expect(r.ok && r.data.status).toBe('draft');
    expect(r.ok && r.data.name).toBe('Invoice entry');
  });

  it.each([
    [['text'], 'C1'],
    [['screenshots'], 'C2'],
    [['video'], 'C3'],
    [['text', 'screenshots'], 'C4'],
    [['text', 'video'], 'C5'],
    [['screenshots', 'video'], 'C6'],
    [['text', 'screenshots', 'video'], 'C7'],
  ] as const)('analysis for %j is %s', async (modes, combo) => {
    const input: WorkflowInput = {
      workflowId: 'wf_demo_b',
      modes: [...modes],
      privacyAcknowledged: true,
      text: { description: TEXT, tools: ['Excel'] },
      screenshots: shots(5),
      video,
    };
    await svc.saveInputs(input);
    const r = await svc.analyze('wf_demo_b');
    expect(r.ok && r.data.combination).toBe(combo);
    expect(r.ok && r.data.steps.length).toBe(6);
  });

  it('one screenshot alone needs more information', async () => {
    await svc.saveInputs({ workflowId: 'wf_demo_b', modes: ['screenshots'], privacyAcknowledged: true, screenshots: shots(1) });
    const r = await svc.analyze('wf_demo_b');
    expect(r.ok && r.data.status).toBe('needs_info');
  });

  it('first test run fails, second passes', async () => {
    const a = await svc.testScript('scr');
    const b = await svc.testScript('scr');
    expect([a.ok && a.data.status, b.ok && b.data.status]).toEqual(['failed', 'passed']);
  });
});

describe('components', () => {
  it('workflow table shows status, category and savings in English', () => {
    wrap(<WorkflowTable workflows={workflows as never} />);
    expect(screen.getByText('Invoice data entry')).toBeTruthy();
    expect(screen.getAllByText('Data entry').length).toBeGreaterThan(0);
    expect(screen.getByText('Analyzed')).toBeTruthy();
    expect(screen.getAllByRole('progressbar')).toHaveLength(4);
  });

  it('workflow table renders in Arabic', () => {
    wrap(<WorkflowTable workflows={workflows as never} />, 'ar');
    expect(screen.getByText('تم التحليل')).toBeTruthy();
  });

  it('form blocks submit and shows errors, then submits the Demo B prefill', () => {
    const submitted: unknown[] = [];
    wrap(<NewWorkflowForm onSubmit={(x) => submitted.push(x)} />);
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(submitted).toHaveLength(0);
    expect(screen.getAllByRole('alert').length).toBeGreaterThanOrEqual(3);
    fireEvent.click(screen.getByRole('button', { name: 'Use the invoice example' }));
    fireEvent.click(screen.getByRole('button', { name: 'Continue' }));
    expect(submitted).toEqual([
      {
        name: 'Invoice data entry',
        category: 'data_entry',
        applications: ['Outlook', 'Adobe Reader', 'Excel'],
        frequency: { perDay: 120, workingDaysPerWeek: 5 },
        expectedOutcome: 'Each invoice number, date and total is in the Excel register.',
      },
    ]);
  });
});
