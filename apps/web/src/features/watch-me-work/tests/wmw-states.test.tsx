/**
 * WBS 5.4.1 — states on all pages and the Arabic pass:
 *  - en.json and ar.json have the same keys and the same placeholders; every message formats
 *    in both locales (ICU plurals included); Western digits only in Arabic;
 *  - every workflow page shows an error state with a working retry;
 *  - the Arabic UI never mixes in the server's English error text; code stays LTR.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { createTranslator, NextIntlClientProvider } from 'next-intl';
import type { ComponentType, ReactNode } from 'react';
import type { ApiResponse } from '@/contracts/common';
import { AnalysisView } from '../components/analysis/AnalysisView';
import { InputStudioView } from '../components/input/InputStudioView';
import { LabView } from '../components/lab/LabView';
import { OpportunitiesView } from '../components/opportunities/OpportunitiesView';
import { ResultsView } from '../components/results/ResultsView';
import { resetWmwMock, wmwMockService as svc } from '../services/wmw.mock';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

vi.mock('next/navigation', () => ({ useRouter: () => ({ push: vi.fn() }) }));

const WAIT = { timeout: 5000 };

type Tree = { [k: string]: string | Tree };
function flat(tree: Tree, prefix = ''): Record<string, string> {
  return Object.entries(tree).reduce<Record<string, string>>((out, [k, v]) => {
    if (typeof v === 'string') out[prefix + k] = v;
    else Object.assign(out, flat(v, `${prefix}${k}.`));
    return out;
  }, {});
}
const EN = flat(en as Tree);
const AR = flat(ar as Tree);
/** Argument names only (`{count, plural…}`, `{name}`), not the text inside plural branches. */
const args = (msg: string) => new Set([...msg.matchAll(/\{(\w+)\s*[,}]/g)].map((m) => m[1]));

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

beforeEach(() => resetWmwMock());
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe('messages', () => {
  it('have the same keys in English and Arabic', () => {
    expect(Object.keys(AR).sort()).toEqual(Object.keys(EN).sort());
  });

  it('use the same placeholders in both languages', () => {
    const diff = Object.keys(EN).filter((k) => [...args(EN[k]!)].sort().join() !== [...args(AR[k]!)].sort().join());
    expect(diff).toEqual([]);
  });

  it('use Western digits in Arabic', () => {
    expect(Object.entries(AR).filter(([, v]) => /[٠-٩]/.test(v)).map(([k]) => k)).toEqual([]);
  });

  it.each(['en', 'ar'] as const)('all format in %s, plurals for 0, 1, 2, 3, 11 and 100', (locale) => {
    const t = createTranslator({ locale, messages: { wmw: locale === 'en' ? en : ar }, namespace: 'wmw' });
    // Every argument gets the number under test (numbers also format fine as plain text).
    const all = locale === 'en' ? EN : AR;
    for (const key of Object.keys(all)) {
      for (const n of [0, 1, 2, 3, 11, 100]) {
        const values = Object.fromEntries([...args(all[key]!)].map((a) => [a, n]));
        const out = t(key as never, values as never) as string;
        expect(out, key).not.toMatch(/^wmw\.|\{/);
      }
    }
  });

  it('Arabic plurals agree with the number', () => {
    const t = createTranslator({ locale: 'ar', messages: { wmw: ar }, namespace: 'wmw' });
    expect(t('results.beforeAfter.before', { count: 1 })).toBe('قبل: خطوة يدوية واحدة');
    expect(t('results.beforeAfter.before', { count: 2 })).toBe('قبل: خطوتان يدويتان');
    expect(t('results.beforeAfter.before', { count: 6 })).toBe('قبل: 6 خطوات يدوية');
    expect(t('analysis.timeline.repeats', { count: 11 })).toBe('تتكرر 11 مرة');
  });
});

const fail = <T,>(code: 'UNKNOWN' | 'VALIDATION', message: string): ApiResponse<T> => ({
  ok: false,
  error: { code, message },
  requestId: 'req_test',
});

const PAGES: [string, ComponentType<{ workflowId: string }>][] = [
  ['input', InputStudioView],
  ['analysis', AnalysisView],
  ['opportunities', OpportunitiesView],
  ['lab', LabView],
  ['results', ResultsView],
];

describe('error states', () => {
  it.each(PAGES)('%s page shows an error with a working retry', async (_name, View) => {
    vi.spyOn(svc, 'getWorkflow').mockResolvedValueOnce(fail('UNKNOWN', 'boom'));
    wrap(<View workflowId="wf_demo_b" />);
    expect(await screen.findByText(en.errors.UNKNOWN, {}, WAIT)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: en.common.retry }));
    await screen.findByRole('heading', { level: 1 }, WAIT);
    await new Promise((r) => setTimeout(r, 600));
    expect(screen.queryByText(en.errors.UNKNOWN)).toBeNull();
  });

  it.each(PAGES)('%s page renders the error in Arabic', async (_name, View) => {
    vi.spyOn(svc, 'getWorkflow').mockResolvedValueOnce(fail('UNKNOWN', 'boom'));
    wrap(<View workflowId="wf_demo_b" />, 'ar');
    expect(await screen.findByText(ar.errors.UNKNOWN, {}, WAIT)).toBeTruthy();
    expect(screen.getByRole('button', { name: ar.common.retry })).toBeTruthy();
  });

  it('keeps the server English detail out of the Arabic UI', async () => {
    vi.spyOn(svc, 'generateScript').mockResolvedValueOnce(fail('VALIDATION', 'English server detail'));
    wrap(<OpportunitiesView workflowId="wf_demo_b" />, 'ar');
    fireEvent.click(await screen.findByRole('button', { name: ar.opportunities.generate }, WAIT));
    const alert = await screen.findByText(ar.errors.VALIDATION, {}, WAIT);
    expect(alert.textContent).not.toContain('English');
  });

  it('adds the server detail in the English UI', async () => {
    vi.spyOn(svc, 'generateScript').mockResolvedValueOnce(fail('VALIDATION', 'Server detail'));
    wrap(<OpportunitiesView workflowId="wf_demo_b" />);
    fireEvent.click(await screen.findByRole('button', { name: en.opportunities.generate }, WAIT));
    expect(await screen.findByText(`${en.errors.VALIDATION} Server detail`, {}, WAIT)).toBeTruthy();
  });
});
