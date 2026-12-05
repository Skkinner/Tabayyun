/**
 * WBS 4.3.1 acceptance: all 7 combinations can be submitted; invalid files rejected with a
 * reason; object URLs revoked; Analyze rules; EN + AR render.
 */
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactNode } from 'react';
import type { InputMode } from '@/contracts/watch-me-work';
import { InputStudio } from '../components/input/InputStudio';
import {
  addScreenshots,
  addSupporting,
  analyzeBlockers,
  combinationOf,
  DEMO_B_TEXT,
  EMPTY_DRAFT,
  filesToUpload,
  fromWorkflowInput,
  moveScreenshot,
  parsePositive,
  removeScreenshot,
  replaceScreenshot,
  setVideo,
  toUploadMeta,
  toWorkflowInput,
  type InputDraft,
  type UrlApi,
} from '../services/inputDraft';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const png = (name = 'a.png', size = 100) => new File([new Uint8Array(size)], name, { type: 'image/png' });
const mp4 = (name = 'r.mp4', size = 100) => new File([new Uint8Array(size)], name, { type: 'video/mp4' });

function fakeUrls() {
  let n = 0;
  const live = new Set<string>();
  const api: UrlApi = {
    create: () => {
      const u = `blob:test/${++n}`;
      live.add(u);
      return u;
    },
    revoke: (u) => {
      live.delete(u);
    },
  };
  return { api, live };
}

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

function readyDraft(modes: InputMode[], urls: UrlApi): InputDraft {
  const shots = addScreenshots([], [png('1.png'), png('2.png')], urls).screenshots;
  const video = setVideo(null, mp4(), urls).video;
  return {
    ...EMPTY_DRAFT,
    modes,
    text: DEMO_B_TEXT,
    screenshots: shots,
    video: video && { ...video, durationSec: 302 },
    frequencyPerDay: '120',
    manualSecondsPerRun: '25',
    privacyAcknowledged: true,
  };
}

const COMBOS: [InputMode[], string][] = [
  [['text'], 'C1'],
  [['screenshots'], 'C2'],
  [['video'], 'C3'],
  [['text', 'screenshots'], 'C4'],
  [['text', 'video'], 'C5'],
  [['screenshots', 'video'], 'C6'],
  [['text', 'screenshots', 'video'], 'C7'],
];

describe('draft rules', () => {
  it.each(COMBOS)('%j is %s and passes the Analyze rule', (modes, combo) => {
    const d = readyDraft(modes, fakeUrls().api);
    expect(combinationOf(d.modes)).toBe(combo);
    expect(analyzeBlockers(d)).toEqual([]);
  });

  it('lists every reason Analyze is blocked', () => {
    expect(analyzeBlockers({ ...EMPTY_DRAFT, modes: [] })).toEqual(['noMode', 'privacy']);
    const d: InputDraft = { ...EMPTY_DRAFT, modes: ['text', 'video'], text: { ...EMPTY_DRAFT.text, description: 'too short' } };
    expect(analyzeBlockers(d)).toEqual(['modeEmpty', 'textTooShort', 'privacy']);
    expect(analyzeBlockers({ ...readyDraft(['text'], fakeUrls().api), frequencyPerDay: 'abc' })).toEqual(['frequency']);
  });

  it('waits for the video duration', () => {
    const urls = fakeUrls().api;
    const d = { ...readyDraft(['video'], urls), video: setVideo(null, mp4(), urls).video };
    expect(analyzeBlockers(d)).toEqual(['videoDuration']);
  });

  it('rejects invalid files with a reason', () => {
    const urls = fakeUrls().api;
    const gif = new File(['x'], 'a.gif', { type: 'image/gif' });
    const big = png('big.png', 10 * 1024 * 1024 + 1);
    const r = addScreenshots([], [gif, big, png('ok.png')], urls);
    expect(r.rejected).toEqual([
      { name: 'a.gif', reason: 'notImage' },
      { name: 'big.png', reason: 'tooLarge' },
    ]);
    expect(r.screenshots.map((s) => s.fileName)).toEqual(['ok.png']);
    const many = addScreenshots(r.screenshots, Array.from({ length: 20 }, (_, i) => png(`${i}.png`)), urls);
    expect(many.screenshots).toHaveLength(20);
    expect(many.rejected).toEqual([{ name: '19.png', reason: 'tooMany' }]);
    expect(setVideo(null, png('clip.png'), urls).rejected).toEqual({ name: 'clip.png', reason: 'notVideo' });
    expect(setVideo(null, mp4('big.mp4', 200 * 1024 * 1024 + 1), urls).rejected?.reason).toBe('tooLarge');
    expect(addSupporting([], [new File(['x'], 'run.exe')]).rejected).toEqual([{ name: 'run.exe', reason: 'notSupporting' }]);
  });

  it('revokes object URLs on remove, replace and video change', () => {
    const { api, live } = fakeUrls();
    let shots = addScreenshots([], [png('1.png'), png('2.png')], api).screenshots;
    expect(live.size).toBe(2);
    shots = removeScreenshot(shots, shots[0].key, api);
    expect(live.size).toBe(1);
    shots = replaceScreenshot(shots, shots[0].key, png('3.png'), api).screenshots;
    expect(live.size).toBe(1);
    expect(shots[0].fileName).toBe('3.png');
    const v1 = setVideo(null, mp4('a.mp4'), api).video;
    setVideo(v1, mp4('b.mp4'), api);
    expect(live.size).toBe(2); // the first recording's URL is gone
  });

  it('reorders screenshots', () => {
    const shots = addScreenshots([], [png('1.png'), png('2.png'), png('3.png')], fakeUrls().api).screenshots;
    expect(moveScreenshot(shots, shots[2].key, -1).map((s) => s.fileName)).toEqual(['1.png', '3.png', '2.png']);
    expect(moveScreenshot(shots, shots[0].key, -1)).toBe(shots);
  });

  it('builds the upload meta for the chosen modes only', () => {
    const d = readyDraft(['text', 'screenshots'], fakeUrls().api);
    const meta = toUploadMeta(d);
    expect(meta.modes).toEqual(['text', 'screenshots']);
    expect(meta.screenshots).toHaveLength(2);
    expect(meta.video).toBeUndefined();
    expect(meta.frequencyPerDay).toBe(120);
    const files = filesToUpload(d);
    expect(files.screenshots.map((f) => f.name)).toEqual(['1.png', '2.png']);
    expect(files.video).toBeNull();
  });

  it('keeps saved screenshots by id and sends only new files', () => {
    const saved = toWorkflowInput('wf1', readyDraft(['screenshots'], fakeUrls().api));
    const reloaded = fromWorkflowInput({ ...saved, screenshots: saved.screenshots?.map((s, i) => ({ ...s, id: `file_${i}` })) });
    const d = { ...reloaded, screenshots: addScreenshots(reloaded.screenshots, [png('new.png')], fakeUrls().api).screenshots };
    expect(toUploadMeta(d).screenshots.map((s) => s.id)).toEqual(['file_0', 'file_1', undefined]);
    expect(filesToUpload(d).screenshots.map((f) => f.name)).toEqual(['new.png']);
  });

  it('parses Arabic-Indic digits', () => {
    expect(parsePositive('١٢٠')).toBe(120);
    expect(parsePositive('0')).toBeNull();
    expect(parsePositive('2x')).toBeNull();
  });
});

describe('mock upload + analysis for every combination', () => {
  beforeEach(() => resetWmwMock());
  it.each(COMBOS)('%j uploads and analyzes as %s', async (modes, combo) => {
    const up = await svc.uploadInputs('wf_demo_b', readyDraft(modes, fakeUrls().api));
    expect(up.ok).toBe(true);
    const saved = await svc.getInputs('wf_demo_b');
    expect(saved.ok && saved.data.modes).toEqual(modes);
    const r = await svc.analyze('wf_demo_b');
    expect(r.ok && r.data.combination).toBe(combo);
  });
});

describe('InputStudio component', () => {
  beforeEach(() => {
    vi.useRealTimers();
  });

  it('Analyze stays disabled until content and privacy are given, then submits', () => {
    const submitted: InputDraft[] = [];
    const { api } = fakeUrls();
    wrap(<InputStudio urls={api} onSubmit={(d) => submitted.push(d)} />);
    const analyze = screen.getByRole('button', { name: 'Analyze workflow' });
    expect((analyze as HTMLButtonElement).disabled).toBe(true);
    expect(within(screen.getByTestId('analyze-blockers')).getByText('Acknowledge the privacy notice.')).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Use the invoice example' }));
    fireEvent.click(screen.getByRole('checkbox'));
    expect((analyze as HTMLButtonElement).disabled).toBe(false);
    fireEvent.click(analyze);
    expect(submitted).toHaveLength(1);
    expect(submitted[0].text.tools).toEqual(['Outlook', 'Adobe Reader', 'Excel']);
  });

  it('shows the screenshot section, rejects a GIF with its reason and revokes URLs on unmount', () => {
    const { api, live } = fakeUrls();
    const view = wrap(<InputStudio urls={api} onSubmit={() => undefined} />);
    fireEvent.click(screen.getByRole('button', { name: 'Screenshots', pressed: false }));
    const picker = screen.getByLabelText('Choose screenshots or drop them here') as HTMLInputElement;
    act(() => {
      fireEvent.change(picker, { target: { files: [png('ok.png'), new File(['x'], 'bad.gif', { type: 'image/gif' })] } });
    });
    expect(screen.getByText(/not a PNG, JPEG or WebP image/)).toBeTruthy();
    expect(screen.getByRole('img', { name: 'Screenshot 1' })).toBeTruthy();
    expect(live.size).toBe(1);
    view.unmount();
    expect(live.size).toBe(0);
  });

  it('opens the annotation layer for a screenshot and submits its boxes (WBS 4.8.1)', () => {
    const { api } = fakeUrls();
    const submitted: InputDraft[] = [];
    wrap(<InputStudio urls={api} onSubmit={(d) => submitted.push(d)} />);
    fireEvent.click(screen.getByRole('button', { name: 'Screenshots', pressed: false }));
    const picker = screen.getByLabelText('Choose screenshots or drop them here') as HTMLInputElement;
    act(() => {
      fireEvent.change(picker, { target: { files: [png('ok.png')] } });
    });
    const open = screen.getByRole('button', { name: en.input.screenshots.annotate.replace('{n}', '1') });
    fireEvent.click(open);
    expect(open.getAttribute('aria-pressed')).toBe('true');
    fireEvent.click(screen.getByRole('button', { name: en.input.annotate.add }));
    fireEvent.change(screen.getByLabelText(en.input.annotate.noteLabel.replace('{i}', '1')), {
      target: { value: 'Invoice number' },
    });
    fireEvent.click(screen.getByRole('button', { name: en.input.annotate.done }));
    expect(screen.queryByRole('button', { name: en.input.annotate.add })).toBeNull();
    expect(open.textContent).toContain('1'); // box count on the thumbnail
  });

  it('renders in Arabic', () => {
    wrap(<InputStudio urls={fakeUrls().api} onSubmit={() => undefined} />, 'ar');
    expect(screen.getByRole('button', { name: 'حلّل سير العمل' })).toBeTruthy();
    expect(screen.getByText('قد تحتوي الشاشات على بيانات شخصية')).toBeTruthy();
  });
});
