import './reset-storage';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { FeasibilityScreen } from '../components/feasibility/FeasibilityScreen';
import { ModelComparisonChart } from '../components/feasibility/ModelComparisonChart';
import { FEASIBILITY } from '../mocks';
import { getProjectRepository } from '../services/project-repository';
import { renderWithIntl } from './render';

class FakeResizeObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
}

beforeAll(() => {
  vi.stubGlobal('ResizeObserver', FakeResizeObserver);
});

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.stubGlobal('ResizeObserver', FakeResizeObserver);
});

function respond(status: number, body: unknown) {
  return vi.fn(async (url: string) => {
    void url;
    return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  });
}

describe('Feasibility page (2.5.3)', () => {
  it('shows the Go decision for Demo A with all checks, models and the staffing caveat', async () => {
    renderWithIntl(<FeasibilityScreen projectId="proj_demo_a" />);
    const decision = await screen.findByTestId('feasibility-decision');
    expect(within(decision).getByText('Go')).toBeInTheDocument();
    expect(document.querySelectorAll('[data-criterion]')).toHaveLength(6);
    const ruleCheck = document.querySelector('[data-criterion="rule_alternative"]') as HTMLElement;
    expect(within(ruleCheck).getByText('Simple rule alternative')).toBeInTheDocument();
    expect(within(ruleCheck).getByText('Warning')).toBeInTheDocument();
    const rows = document.querySelectorAll('tbody tr[data-model]');
    expect(rows).toHaveLength(7);
    const best = document.querySelector('tr[data-model="autogluon"]') as HTMLElement;
    expect(within(best).getByText('Best')).toBeInTheDocument();
    const naive = document.querySelector('tr[data-model="naive_seasonal"]') as HTMLElement;
    expect(within(naive).getByText('Baseline')).toBeInTheDocument();
    expect(within(naive).getByText('27.08')).toBeInTheDocument();
    expect(within(naive).getByText('Measured')).toBeInTheDocument();
    expect(screen.queryByText('Illustrative')).not.toBeInTheDocument();
    expect(screen.getByText(/forecasts patient demand, not staffing/)).toBeInTheDocument();
    expect(screen.getByText('Simulated')).toBeInTheDocument();
    expect(within(screen.getByRole('region', { name: 'Rule-based alternative' })).getByText(FEASIBILITY.en.go.ruleAlternative)).toBeInTheDocument();
    expect(screen.getByRole('radio', { name: 'Go' })).toHaveAttribute('aria-checked', 'true');
    expect(screen.getByRole('link', { name: 'Continue to the report' })).toHaveAttribute('href', '/projects/proj_demo_a/report');
  });

  it('switches mock scenarios and shows the No-Go path without models', async () => {
    renderWithIntl(<FeasibilityScreen projectId="proj_demo_a" />);
    await screen.findByTestId('feasibility-decision');
    fireEvent.click(screen.getByRole('radio', { name: 'No-Go' }));
    await waitFor(() => expect(within(screen.getByTestId('feasibility-decision')).getByText('No-Go')).toBeInTheDocument());
    expect(screen.getByText('No models were trained')).toBeInTheDocument();
    const ruleCard = screen.getByRole('region', { name: 'Rule-based alternative' });
    expect(within(ruleCard).getByText(/civil_defense_approval/)).toBeInTheDocument();
    expect(within(ruleCard).getByText('Fail')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('radio', { name: 'Needs more data' }));
    await waitFor(() => expect(within(screen.getByTestId('feasibility-decision')).getByText('Needs more data')).toBeInTheDocument());
    expect(screen.getByText(/Agree the target/)).toBeInTheDocument();
  });

  it('shows Demo C in Arabic with Arabic notes', async () => {
    renderWithIntl(<FeasibilityScreen projectId="proj_demo_c" />, 'ar');
    const decision = await screen.findByTestId('feasibility-decision');
    expect(within(decision).getByText('لا نمضي')).toBeInTheDocument();
    expect(screen.getByText('لم يُدرَّب أي نموذج')).toBeInTheDocument();
    expect(screen.getAllByText(/قاعدة بسيطة تفسر ذلك/).length).toBeGreaterThan(0);
    expect(screen.getByText('فحوصات الجاهزية')).toBeInTheDocument();
  });

  it('marks the feasibility stage as done on the project', async () => {
    renderWithIntl(<FeasibilityScreen projectId="proj_demo_a" />);
    await screen.findByTestId('feasibility-decision');
    await waitFor(async () => {
      const project = await getProjectRepository().get('proj_demo_a');
      expect(project?.stages.feasibility).toBe('done');
      expect(project?.status).toBe('feasibility');
    });
  });

  it('asks for an approved problem statement in API mode', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    vi.stubGlobal(
      'fetch',
      respond(422, {
        ok: false,
        requestId: 'r1',
        error: { code: 'VALIDATION', message: 'Approve first', details: { needsApproval: true } },
      }),
    );
    renderWithIntl(<FeasibilityScreen projectId="p1" />);
    expect(await screen.findByText('Approve the problem statement first')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Go to the problem statement' })).toHaveAttribute('href', '/projects/p1/problem');
  });

  it('runs the assessment again with refresh in API mode', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    const fetchMock = respond(200, { ok: true, origin: 'ai', requestId: 'r1', data: { ...FEASIBILITY.en.go, origin: 'ai' } });
    vi.stubGlobal('fetch', fetchMock);
    renderWithIntl(<FeasibilityScreen projectId="p1" />);
    await screen.findByTestId('feasibility-decision');
    expect(screen.getByText('AI-generated')).toBeInTheDocument();
    expect(String(fetchMock.mock.calls[0][0])).toContain('/api/projects/p1/feasibility?locale=en');
    fireEvent.click(screen.getByRole('button', { name: 'Run again' }));
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
    expect(String(fetchMock.mock.calls[1][0])).toContain('refresh=true');
    expect(screen.queryByRole('radiogroup')).not.toBeInTheDocument();
  });

  it('shows a retry on server errors', async () => {
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    vi.stubGlobal('fetch', vi.fn(async () => Promise.reject(new Error('offline'))));
    renderWithIntl(<FeasibilityScreen projectId="p1" />);
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Try again' })).toBeInTheDocument();
  });

  it('describes every model in the chart label, right to left in Arabic', () => {
    renderWithIntl(<ModelComparisonChart evaluations={FEASIBILITY.ar.go.evaluations} />, 'ar');
    const figure = screen.getByRole('img');
    expect(figure.getAttribute('aria-label')).toContain('الموسمي البسيط 27.08');
    expect(figure.getAttribute('aria-label')).toContain('AutoGluon 21.15');
  });
});
