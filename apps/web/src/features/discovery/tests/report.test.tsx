import './reset-storage';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { EvidenceRef } from '../components/report/EvidenceRef';
import { ReportContents } from '../components/report/ReportContents';
import { ReportPreview } from '../components/report/ReportPreview';
import { ReportSection } from '../components/report/ReportSection';
import { REPORT_EVIDENCE, REPORTS } from '../mocks';
import type { EvidenceItem } from '../types';
import { renderWithIntl } from './render';

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

function json(status: number, body: unknown) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
}

function evidenceMap(locale: 'en' | 'ar') {
  const items: Record<string, EvidenceItem> = {};
  for (const item of REPORT_EVIDENCE.A[locale].items) items[item.id] = item;
  return items;
}

function apiServer(options: { report?: boolean; failGenerate?: boolean; groundingFailed?: boolean } = {}) {
  const state = { written: options.report ?? false, approvedAt: null as string | null };
  const calls: string[] = [];
  const fetchMock = vi.fn(async (url: string, init?: RequestInit) => {
    const method = init?.method ?? 'GET';
    const address = new URL(url);
    const locale = (address.searchParams.get('locale') ?? 'en') as 'en' | 'ar';
    calls.push(`${method} ${address.pathname}?locale=${locale}`);
    if (method === 'POST' && address.pathname.endsWith('/report/approve')) {
      if (options.groundingFailed) {
        return json(422, { ok: false, requestId: 'r', error: { code: 'VALIDATION', message: 'blocked', details: { groundingFailed: true } } });
      }
      state.approvedAt = '2026-12-03T09:00:00Z';
    } else if (method === 'POST' && address.pathname.endsWith('/report')) {
      if (options.failGenerate) {
        return json(503, { ok: false, requestId: 'r', error: { code: 'UNKNOWN', message: 'AI down', details: { retry: true, ai: true } } });
      }
      state.written = true;
    }
    if (!state.written) {
      return json(422, { ok: false, requestId: 'r', error: { code: 'VALIDATION', message: 'none', details: { needsReport: true } } });
    }
    if (address.pathname.endsWith('/report/evidence')) {
      const evidence = REPORT_EVIDENCE.A[locale];
      const grounding = options.groundingFailed
        ? { ...evidence.grounding, passed: false, ungrounded: ['37'], unknownRefs: ['data.invented'], sectionsWithoutEvidence: ['risks'] }
        : evidence.grounding;
      return json(200, { ok: true, origin: 'computed', requestId: 'r', data: { ...evidence, projectId: 'p1', grounding } });
    }
    const report = {
      ...REPORTS.A[locale],
      projectId: 'p1',
      origin: 'ai',
      status: state.approvedAt ? 'approved' : 'draft',
      approvedAt: state.approvedAt ?? undefined,
    };
    if (options.groundingFailed) report.sections = report.sections.map((part, index) => (index === 0 ? { ...part, evidenceRefs: [...part.evidenceRefs, 'data.invented'] } : part));
    return json(200, { ok: true, origin: 'ai', requestId: 'r', data: report });
  });
  return { fetchMock, calls };
}

describe('Report page (2.6.2)', () => {
  it('shows all 11 sections, the contents and the grounding result for Demo A', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    expect(await screen.findByRole('heading', { name: 'Executive summary' })).toBeInTheDocument();
    const article = screen.getByTestId('report-article');
    expect(within(article).getAllByRole('heading', { level: 2 })).toHaveLength(11);
    const contents = screen.getByRole('navigation', { name: 'Contents' });
    expect(within(contents).getAllByRole('link')).toHaveLength(11);
    expect(within(contents).getByRole('link', { name: 'Model evaluation' })).toHaveAttribute('href', '#report-section-evaluation');
    const count = REPORT_EVIDENCE.A.en.grounding.numbersChecked;
    expect(screen.getByText(`All ${count} numbers in this report match the inputs.`)).toBeInTheDocument();
    expect(within(article).getByText('Draft')).toBeInTheDocument();
    expect(within(article).getByText('Simulated')).toBeInTheDocument();
  });

  it('switches the report language without changing the interface language', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    await screen.findByRole('heading', { name: 'Executive summary' });
    fireEvent.click(screen.getByRole('radio', { name: 'العربية' }));
    const heading = await screen.findByRole('heading', { name: 'الملخص التنفيذي' });
    const article = heading.closest('article')!;
    expect(article).toHaveAttribute('dir', 'rtl');
    expect(article).toHaveAttribute('lang', 'ar');
    expect(within(article).getByText('التقرير التشخيصي')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Approve report' })).toBeInTheDocument();
    expect(screen.getByRole('radio', { name: 'العربية' })).toHaveAttribute('aria-checked', 'true');
  });

  it('opens the source behind an evidence id', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    await screen.findByRole('heading', { name: 'Model evaluation' });
    const section = document.getElementById('report-section-evaluation')!;
    const chip = within(section).getByRole('button', { name: 'model.improvement' });
    fireEvent.click(chip);
    expect(chip).toHaveAttribute('aria-expanded', 'true');
    const detail = within(section).getByRole('region', { name: 'model.improvement' });
    expect(within(detail).getByText('Best model compared with the naive baseline')).toBeInTheDocument();
    expect(within(detail).getByText('AutoGluon: 22%')).toBeInTheDocument();
    expect(within(detail).getByText('Model evaluation on the time-ordered holdout')).toBeInTheDocument();
    fireEvent.click(chip);
    expect(within(section).queryByRole('region', { name: 'model.improvement' })).not.toBeInTheDocument();
  });

  it('approves both languages with one timestamp', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    fireEvent.click(await screen.findByRole('button', { name: 'Approve report' }));
    expect(await screen.findByTestId('report-approved-at')).toHaveTextContent(/^Approved on /);
    expect(within(screen.getByTestId('report-article')).getByText('Approved')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Approve report' })).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: 'العربية' }));
    const arabic = await screen.findByRole('heading', { name: 'الملخص التنفيذي' });
    expect(within(arabic.closest('article')!).getByText('معتمد')).toBeInTheDocument();
  });

  it('prints through the browser print dialog', async () => {
    const print = vi.fn();
    vi.stubGlobal('print', print);
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    fireEvent.click(await screen.findByRole('button', { name: 'Print or save as PDF' }));
    expect(print).toHaveBeenCalledTimes(1);
  });

  it('renders the Arabic interface and report right to left', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_c" />, 'ar');
    const heading = await screen.findByRole('heading', { name: 'الملخص التنفيذي' });
    expect(heading.closest('article')).toHaveAttribute('dir', 'rtl');
    expect(screen.getByRole('button', { name: 'اعتمد التقرير' })).toBeInTheDocument();
    expect(screen.getByText('الخطوة ٥ · عالِج')).toBeInTheDocument();
  });

  it('asks to write the report first and writes it in API mode', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    const { fetchMock, calls } = apiServer();
    vi.stubGlobal('fetch', fetchMock);
    renderWithIntl(<ReportPreview projectId="p1" />);
    expect(await screen.findByText('No report yet')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: 'Write the report' }));
    expect(await screen.findByRole('heading', { name: 'Executive summary' })).toBeInTheDocument();
    expect(calls).toContain('POST /api/projects/p1/report?locale=en');
    expect(within(screen.getByTestId('report-article')).getByText('AI-generated')).toBeInTheDocument();
  });

  it('blocks approval and lists what is not grounded', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    vi.stubGlobal('fetch', apiServer({ report: true, groundingFailed: true }).fetchMock);
    renderWithIntl(<ReportPreview projectId="p1" />);
    const bar = await screen.findByTestId('report-approve-bar');
    expect(within(bar).getByText('Approval is blocked: the report contains something that is not in the inputs.')).toBeInTheDocument();
    expect(within(bar).getByText('Numbers not found in the inputs: 37')).toBeInTheDocument();
    expect(within(bar).getByText('Evidence links that do not exist: data.invented')).toBeInTheDocument();
    expect(within(bar).getByText('Sections without evidence: Risks and limitations')).toBeInTheDocument();
    expect(within(bar).getByRole('button', { name: 'Approve report' })).toBeDisabled();
    const missing = screen.getAllByRole('button', { name: 'data.invented' })[0];
    fireEvent.click(missing);
    expect(screen.getByText('Not in the evidence list')).toBeInTheDocument();
  });

  it('shows a retry when the AI service fails while writing', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    const { fetchMock, calls } = apiServer({ failGenerate: true });
    vi.stubGlobal('fetch', fetchMock);
    renderWithIntl(<ReportPreview projectId="p1" />);
    fireEvent.click(await screen.findByRole('button', { name: 'Write the report' }));
    expect(await screen.findByRole('alert')).toHaveTextContent('The AI service did not answer. Please try again.');
    fireEvent.click(screen.getByRole('button', { name: 'Try again' }));
    await waitFor(() => expect(calls.filter((call) => call.startsWith('POST')).length).toBe(2));
  });

  it('points to feasibility when it has not been run', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => json(422, { ok: false, requestId: 'r', error: { code: 'VALIDATION', message: 'run first', details: { needsFeasibility: true } } })),
    );
    renderWithIntl(<ReportPreview projectId="p1" />);
    expect(await screen.findByText('Run the feasibility assessment first')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Go to feasibility' })).toHaveAttribute('href', '/projects/p1/feasibility');
  });
});

describe('Report components (snapshots)', () => {
  it('keeps ISO dates left to right inside Arabic text', () => {
    const section = REPORTS.A.ar.sections[0];
    const { container } = renderWithIntl(<ReportSection section={section} evidence={evidenceMap('ar')} sourcesLabel="المصادر" />, 'ar');
    const dates = Array.from(container.querySelectorAll('bdi[dir="ltr"]')).map((node) => node.textContent);
    expect(dates).toContain('2026-12-01');
  });

  it('renders an English section with evidence chips', () => {
    const section = REPORTS.A.en.sections[7];
    const { container } = renderWithIntl(<ReportSection section={section} evidence={evidenceMap('en')} sourcesLabel="Sources" />);
    expect(container.firstChild).toMatchSnapshot();
  });

  it('renders an Arabic section with evidence chips', () => {
    const section = REPORTS.A.ar.sections[3];
    const { container } = renderWithIntl(<ReportSection section={section} evidence={evidenceMap('ar')} sourcesLabel="المصادر" />, 'ar');
    expect(container.firstChild).toMatchSnapshot();
  });

  it('renders the contents in Arabic', () => {
    const { container } = renderWithIntl(<ReportContents sections={REPORTS.A.ar.sections} locale="ar" />, 'ar');
    expect(container.firstChild).toMatchSnapshot();
  });

  it('renders a missing evidence id in the error style', () => {
    const toggle = vi.fn();
    const { container } = renderWithIntl(<EvidenceRef refId="data.invented" expanded={false} controls="x" onToggle={toggle} />);
    expect(container.firstChild).toMatchSnapshot();
    fireEvent.click(screen.getByRole('button', { name: 'data.invented' }));
    expect(toggle).toHaveBeenCalledTimes(1);
  });
});
