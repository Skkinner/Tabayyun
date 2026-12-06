/**
 * WBS 4.4.3 acceptance: the analysis page renders all 7 input combinations and the
 * insufficient-information case; every step shows evidence and certainty; inferred steps and
 * conflicts must be confirmed before continuing; edits are saved through the service. EN + AR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import type { InputMode, WorkflowInput, WorkflowStep } from '@/contracts/watch-me-work';
import { AnalysisView } from '../components/analysis/AnalysisView';
import { WorkflowEditor } from '../components/analysis/WorkflowEditor';
import { addStep, clock, confirmStep, deleteStep, editStep, incomplete, moveStep, unconfirmed } from '../services/stepsEdit';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const push = vi.fn();
vi.mock('next/navigation', () => ({ useRouter: () => ({ push }) }));

const WAIT = { timeout: 4000 };

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

const TEXT =
  'Every working day I open each invoice PDF from Outlook, copy the number, date and total into the Excel register, then save.';

function inputFor(workflowId: string, modes: InputMode[]): WorkflowInput {
  return {
    workflowId,
    modes,
    privacyAcknowledged: true,
    text: modes.includes('text') ? { description: TEXT, tools: ['Outlook', 'Excel'] } : undefined,
    screenshots: modes.includes('screenshots')
      ? [1, 2, 3].map((n) => ({ id: `shot-${n}`, fileName: `${n}.png`, mimeType: 'image/png' as const, sizeBytes: 10, order: n }))
      : undefined,
    video: modes.includes('video') ? { fileName: 'r.mp4', mimeType: 'video/mp4', sizeBytes: 10, durationSec: 302 } : undefined,
    frequencyPerDay: 120,
  };
}

const continueBtn = () => screen.getByRole('button', { name: en.analysis.continue });

beforeEach(() => {
  resetWmwMock();
  push.mockReset();
});
afterEach(cleanup);

describe('stepsEdit helpers', () => {
  const base = (): WorkflowStep[] =>
    ['a', 'b', 'c'].map((id, i) => ({
      id,
      order: i + 1,
      description: `Step ${id}`,
      application: 'Excel',
      evidence: [],
      confidence: 0.8,
      certainty: id === 'b' ? 'inferred' : 'observed',
      repeated: false,
    }));

  it('reorders, deletes and adds with renumbering', () => {
    expect(moveStep(base(), 'c', -1).map((s) => [s.id, s.order])).toEqual([
      ['a', 1],
      ['c', 2],
      ['b', 3],
    ]);
    expect(moveStep(base(), 'a', -1).map((s) => s.id)).toEqual(['a', 'b', 'c']);
    expect(deleteStep(base(), 'a').map((s) => s.order)).toEqual([1, 2]);
    const added = addStep(base(), 'a');
    expect(added.steps.map((s) => s.id)).toEqual(['a', added.id, 'b', 'c']);
    expect(incomplete(added.steps).map((s) => s.id)).toEqual([added.id]);
  });

  it('confirming or editing an inferred step makes it user_confirmed', () => {
    expect(unconfirmed(base())).toHaveLength(1);
    expect(unconfirmed(confirmStep(base(), 'b'))).toHaveLength(0);
    const edited = editStep(base(), 'b', 'description', 'Open the PDF');
    expect(edited[1]).toMatchObject({ certainty: 'user_confirmed', editedByUser: true, description: 'Open the PDF' });
  });

  it('reads Arabic-Indic digits for seconds and formats a clock', () => {
    expect(editStep(base(), 'a', 'estimatedSeconds', '١٢')[0]?.estimatedSeconds).toBe(12);
    expect(editStep(base(), 'a', 'estimatedSeconds', 'x')[0]?.estimatedSeconds).toBeUndefined();
    expect(clock(75)).toBe('01:15');
  });
});

describe('WorkflowEditor', () => {
  it('confirms an inferred step and deletes a step through onChange', () => {
    const steps: WorkflowStep[] = [
      { id: 's1', order: 1, description: 'Open', application: 'Outlook', evidence: [], confidence: 0.5, certainty: 'inferred', repeated: false },
      { id: 's2', order: 2, description: 'Copy', application: 'Excel', evidence: [], confidence: 0.9, certainty: 'observed', repeated: false },
    ];
    const onChange = vi.fn();
    wrap(<WorkflowEditor steps={steps} repeatCounts={{}} selectedId={null} onSelect={() => {}} onChange={onChange} />);
    fireEvent.click(screen.getByRole('button', { name: en.analysis.editor.confirm }));
    expect(onChange.mock.calls[0]?.[0][0].certainty).toBe('user_confirmed');
    fireEvent.click(screen.getByRole('button', { name: 'Delete step 2' }));
    expect(onChange.mock.calls[1]?.[0]).toHaveLength(1);
  });
});

const COMBOS: [InputMode[], string][] = [
  [['text'], 'C1'],
  [['screenshots'], 'C2'],
  [['video'], 'C3'],
  [['text', 'screenshots'], 'C4'],
  [['text', 'video'], 'C5'],
  [['screenshots', 'video'], 'C6'],
  [['text', 'screenshots', 'video'], 'C7'],
];

describe('AnalysisView — 7 input combinations', () => {
  it.each(COMBOS)('%j renders %s with evidence and certainty on every step', async (modes, combo) => {
    await svc.saveInputs(inputFor('wf_weekly_report', modes));
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    const label = await screen.findByTestId('combination', {}, WAIT);
    expect(label.textContent).toBe(en.analysis.combination[combo as keyof typeof en.analysis.combination]);

    const cards = screen.getAllByTestId(/^step-\d+$/);
    expect(cards.length).toBeGreaterThan(0);
    for (const card of cards) {
      // certainty chip + at least one evidence source icon
      expect(within(card).getByText(/Observed|Guessed|Confirmed by you/)).toBeTruthy();
      expect(card.querySelector('[aria-label="Description"], [aria-label="Screenshot"], [aria-label="Recording"]')).not.toBeNull();
    }
    // the evidence panel shows the first step
    expect(screen.getByRole('complementary').textContent).toContain('1.');

    const hasInferred = screen.queryAllByRole('button', { name: en.analysis.editor.confirm }).length > 0;
    const hasConflict = screen.queryByRole('alert') !== null;
    expect(continueBtn()).toHaveProperty('disabled', hasInferred || hasConflict);
    if (modes.includes('video')) expect(screen.getByText(en.analysis.timeline.loopTitle)).toBeTruthy();
    if (combo === 'C7') expect(hasConflict).toBe(true);
  }, 10000);
});

describe('AnalysisView — flows', () => {
  it('blocks Continue until inferred steps are confirmed, then saves and moves on', async () => {
    await svc.saveInputs(inputFor('wf_weekly_report', ['text']));
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    await screen.findByTestId('combination', {}, WAIT);
    expect(continueBtn()).toHaveProperty('disabled', true);
    expect(screen.getByText('Confirm 2 guessed steps.')).toBeTruthy();

    for (const b of screen.getAllByRole('button', { name: en.analysis.editor.confirm })) fireEvent.click(b);
    fireEvent.change(within(screen.getByTestId('step-1')).getByLabelText(en.analysis.editor.description), {
      target: { value: 'Open Outlook inbox' },
    });
    expect(continueBtn()).toHaveProperty('disabled', false);
    fireEvent.click(continueBtn());

    await waitFor(() => expect(push).toHaveBeenCalledWith('/automations/wf_weekly_report/opportunities'), WAIT);
    const w = await svc.getWorkflow('wf_weekly_report');
    expect(w.ok && w.data.steps[0]?.description).toBe('Open Outlook inbox');
    expect(w.ok && w.data.steps.every((s) => s.certainty !== 'inferred')).toBe(true);
  }, 10000);

  it('requires confirming the conflict on the seeded Demo B analysis', async () => {
    wrap(<AnalysisView workflowId="wf_demo_b" />);
    const alert = await screen.findByRole('alert', {}, WAIT);
    expect(alert.textContent).toContain('120');
    expect(continueBtn()).toHaveProperty('disabled', true);
    fireEvent.click(within(alert).getByRole('checkbox'));
    expect(continueBtn()).toHaveProperty('disabled', false);
  });

  it('asks clarification questions when information is insufficient, then re-analyses', async () => {
    await svc.saveInputs({ ...inputFor('wf_weekly_report', ['screenshots']), screenshots: inputFor('x', ['screenshots']).screenshots?.slice(0, 1) });
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    expect(await screen.findByText(en.analysis.questions.blockingTitle, {}, WAIT)).toBeTruthy();
    expect(screen.queryByTestId('step-1')).toBeNull();

    const boxes = screen.getAllByRole('textbox');
    fireEvent.change(boxes[0]!, { target: { value: 'I open Outlook first, then the PDF, then Excel.' } });
    fireEvent.click(screen.getByRole('button', { name: en.analysis.questions.submit }));
    await screen.findByTestId('step-1', {}, WAIT);
    const inp = await svc.getInputs('wf_weekly_report');
    expect(inp.ok && inp.data.overallDescription).toContain('I open Outlook first');
  }, 10000);

  it('shows an empty state for a workflow without inputs', async () => {
    wrap(<AnalysisView workflowId="wf_permit_forms" />);
    expect(await screen.findByText(en.analysis.empty.title, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('link', { name: en.analysis.empty.action }).getAttribute('href')).toBe('/automations/wf_permit_forms/input');
  });

  it('shows an error for an unknown workflow', async () => {
    wrap(<AnalysisView workflowId="wf_nope" />);
    expect(await screen.findByText(en.errors.NOT_FOUND, {}, WAIT)).toBeTruthy();
  });

  it('renders in Arabic', async () => {
    wrap(<AnalysisView workflowId="wf_demo_b" />, 'ar');
    expect(await screen.findByText(ar.analysis.combination.C7, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('heading', { level: 1 }).textContent).toContain(ar.analysis.heading);
    expect(screen.getByRole('button', { name: ar.analysis.continue })).toBeTruthy();
  });
});

describe('AnalysisView after the inputs change', () => {
  it('runs the analysis again instead of showing the one from the old inputs', async () => {
    await svc.saveInputs(inputFor('wf_weekly_report', ['text']));
    await svc.analyze('wf_weekly_report');
    await svc.saveInputs(inputFor('wf_weekly_report', ['text', 'screenshots'])); // back to input_ready
    const spy = vi.spyOn(svc, 'analyze');
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    await waitFor(() => expect(spy).toHaveBeenCalledTimes(1), WAIT);
    await waitFor(async () => {
      const w = await svc.getWorkflow('wf_weekly_report');
      expect(w.ok && w.data.status).toBe('analyzed');
    }, WAIT);
    spy.mockRestore();
  });

  it('shows the stored analysis when the inputs have not changed since', async () => {
    const spy = vi.spyOn(svc, 'analyze');
    wrap(<AnalysisView workflowId="wf_demo_b" />);
    expect(await screen.findByRole('button', { name: en.analysis.continue }, WAIT)).toBeTruthy();
    expect(spy).not.toHaveBeenCalled();
    spy.mockRestore();
  });
});
