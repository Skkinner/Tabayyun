/**
 * WBS 4.4.3 — the analysis page's recording player, keyframe strip and screenshot sequence:
 * the player plays the recording kept in memory (or explains it was deleted), key moments seek
 * the player and select their step, screenshots appear in step order with inferred-step flags
 * between them. EN + AR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import type { Screenshot, WorkflowInput, WorkflowStep } from '@/contracts/watch-me-work';
import { AnalysisView } from '../components/analysis/AnalysisView';
import { KeyframeStrip, keyframeAt } from '../components/analysis/KeyframeStrip';
import { ScreenshotSequence, sequence } from '../components/analysis/ScreenshotSequence';
import { VideoPlayer } from '../components/analysis/VideoPlayer';
import { forgetRecordings, rememberRecording } from '../services/recordingCache';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }));

const A = en.analysis;
const WAIT = { timeout: 5000 };

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

const shot = (n: number): Screenshot => ({ id: `shot-0${n}`, fileName: `${n}.png`, mimeType: 'image/png', sizeBytes: 10, order: n });
const step = (order: number, certainty: WorkflowStep['certainty'], refs: string[]): WorkflowStep => ({
  id: `step-${order}`,
  order,
  description: `Step ${order}`,
  application: 'Excel',
  evidence: refs.map((ref) => ({ source: 'screenshots' as const, ref })),
  confidence: 0.9,
  certainty,
  repeated: false,
});

beforeEach(() => {
  resetWmwMock();
  forgetRecordings();
  Object.assign(URL, { createObjectURL: vi.fn(() => 'blob:rec'), revokeObjectURL: vi.fn() });
});
afterEach(cleanup);

describe('VideoPlayer', () => {
  it('explains the recording was deleted when there is nothing to play', () => {
    wrap(<VideoPlayer file={null} seek={null} />);
    expect(screen.getByRole('note').textContent).toBe(A.recording.deleted);
  });

  it('plays the file kept in memory, seeks on request, and explains a format it cannot play', () => {
    const file = new File(['x'], 'r.mp4', { type: 'video/mp4' });
    const { rerender } = wrap(<VideoPlayer file={file} seek={null} />);
    const video = screen.getByLabelText(A.recording.player) as HTMLVideoElement;
    expect(video.getAttribute('src')).toBe('blob:rec');
    expect(video.getAttribute('dir')).toBe('ltr');
    rerender(
      <NextIntlClientProvider locale="en" messages={{ wmw: en }}>
        <VideoPlayer file={file} seek={{ sec: 12.5, n: 1 }} />
      </NextIntlClientProvider>,
    );
    expect(video.currentTime).toBe(12.5);
    fireEvent.error(video);
    expect(screen.getByRole('note').textContent).toBe(A.recording.cantPlay);
  });
});

describe('KeyframeStrip', () => {
  const kfs = [
    { index: 0, startSec: 0, endSec: 4 },
    { index: 1, startSec: 4, endSec: 8.5 },
    { index: 2, startSec: 8.5, endSec: 12.5 },
  ];

  it('finds the key moment a time falls in', () => {
    expect(keyframeAt(kfs, 5)?.index).toBe(1);
    expect(keyframeAt(kfs, 8.5)?.index).toBe(2);
    expect(keyframeAt(kfs, null)).toBeNull();
  });

  it('shows thumbnails with LTR times, marks the active one, and reports a choice', () => {
    const onSelect = vi.fn();
    wrap(<KeyframeStrip keyframes={kfs} urlFor={(i) => (i === 0 ? 'blob:k0' : null)} activeSec={5} onSelect={onSelect} />);
    expect(screen.getByRole('heading', { name: '3 key moments' })).toBeTruthy();
    const second = screen.getByRole('button', { name: 'Key moment at 00:04' });
    expect(second.getAttribute('aria-pressed')).toBe('true');
    expect(screen.getByRole('button', { name: 'Key moment at 00:00' }).querySelector('img')?.getAttribute('src')).toBe('blob:k0');
    fireEvent.click(screen.getByRole('button', { name: 'Key moment at 00:08' }));
    expect(onSelect).toHaveBeenCalledWith(kfs[2]);
  });

  it('renders nothing without key moments', () => {
    const { container } = wrap(<KeyframeStrip keyframes={[]} urlFor={() => null} activeSec={null} onSelect={() => {}} />);
    expect(container.textContent).toBe('');
  });
});

describe('ScreenshotSequence', () => {
  const shots = [shot(2), shot(1), shot(3)]; // out of order on purpose
  const steps = [
    step(1, 'observed', ['shot-01']),
    step(2, 'inferred', []), // between screenshots 1 and 2
    step(3, 'observed', ['shot-02']),
    step(4, 'inferred', ['inferred']),
    step(5, 'observed', ['shot-03']),
  ];

  it('orders screenshots and places inferred steps between them', () => {
    const { order, cited, inferredAfter } = sequence(shots, steps);
    expect(order.map((s) => s.id)).toEqual(['shot-01', 'shot-02', 'shot-03']);
    expect(cited.map((c) => c.map((s) => s.order))).toEqual([[1], [3], [5]]);
    expect([...inferredAfter.entries()].map(([k, v]) => [k, v.map((s) => s.order)])).toEqual([
      [0, [2]],
      [1, [4]],
    ]);
  });

  it('selects the step of a screenshot or of an inferred flag', () => {
    const onSelect = vi.fn();
    wrap(<ScreenshotSequence screenshots={shots} steps={steps} urlFor={() => null} selectedId="step-3" onSelect={onSelect} />);
    const items = within(screen.getByRole('list')).getAllByRole('button');
    expect(items.map((b) => b.getAttribute('aria-label') ?? b.textContent)).toEqual([
      'Screenshot 1 · steps 1',
      'Inferred step 2: Step 2',
      'Screenshot 2 · steps 3',
      'Inferred step 4: Step 4',
      'Screenshot 3 · steps 5',
    ]);
    expect(items[2]!.getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(items[1]!);
    expect(onSelect).toHaveBeenLastCalledWith('step-2');
    fireEvent.click(items[4]!);
    expect(onSelect).toHaveBeenLastCalledWith('step-5');
  });

  it('renders in Arabic', () => {
    wrap(<ScreenshotSequence screenshots={shots} steps={steps} urlFor={() => null} selectedId={null} onSelect={() => {}} />, 'ar');
    expect(screen.getByRole('heading', { name: '3 لقطات شاشة بترتيب الخطوات' })).toBeTruthy();
    expect(screen.getByRole('button', { name: 'اللقطة 1 · الخطوات 1' })).toBeTruthy();
  });
});

describe('AnalysisView with a recording and screenshots', () => {
  const input = (): WorkflowInput => ({
    workflowId: 'wf_weekly_report',
    modes: ['text', 'screenshots', 'video'],
    privacyAcknowledged: true,
    text: { description: 'Every day I copy the invoice number, date and total from each PDF into Excel.', tools: ['Excel'] },
    screenshots: [1, 3, 4, 5].map(shot),
    video: { fileName: 'r.mp4', mimeType: 'video/mp4', sizeBytes: 10, durationSec: 302 },
  });

  it('shows the key moments, seeks to them and selects their step', async () => {
    await svc.saveInputs(input());
    rememberRecording('wf_weekly_report', new File(['x'], 'r.mp4', { type: 'video/mp4' }));
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    expect(await screen.findByRole('heading', { name: A.recording.title }, WAIT)).toBeTruthy();
    const video = (await screen.findByLabelText(A.recording.player, {}, WAIT)) as HTMLVideoElement;
    expect(await screen.findByRole('heading', { name: '6 key moments' }, WAIT)).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Key moment at 00:08' }));
    expect(video.currentTime).toBe(8.5);
    expect(screen.getByRole('button', { name: 'Key moment at 00:08' }).getAttribute('aria-pressed')).toBe('true');
    // Step 3 (00:08) is selected, so its screenshot (shot-04, the third uploaded) is marked.
    expect(screen.getByRole('button', { name: 'Screenshot 3 · steps 3' }).getAttribute('aria-pressed')).toBe('true');
  });

  it('waits for an analysis already running instead of starting another one', async () => {
    await svc.saveInputs(input());
    await svc.analyze('wf_weekly_report');
    const real = svc.getWorkflow.bind(svc);
    const getWorkflow = vi.spyOn(svc, 'getWorkflow').mockImplementationOnce(async (id) => {
      const w = await real(id);
      return w.ok ? { ...w, data: { ...w.data, status: 'analyzing' as const } } : w;
    });
    const analyze = vi.spyOn(svc, 'analyze');
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    expect(await screen.findByRole('heading', { name: A.recording.title }, WAIT)).toBeTruthy();
    expect(getWorkflow.mock.calls.length).toBeGreaterThanOrEqual(2);
    expect(analyze).not.toHaveBeenCalled();
  });

  it('says the recording was deleted after a reload', async () => {
    await svc.saveInputs(input());
    wrap(<AnalysisView workflowId="wf_weekly_report" />);
    expect(await screen.findByText(A.recording.deleted, {}, WAIT)).toBeTruthy();
  });
});
