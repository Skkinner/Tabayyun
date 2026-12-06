import './reset-storage';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiDiscoveryService, feasibilityQuery } from '../services/discovery.api';
import { mockDiscoveryService } from '../services/discovery.mock';
import { discoveryDataSource, getDiscoveryService } from '../services/discovery.service';

function respond(status: number, body: unknown) {
  return vi.fn().mockResolvedValue({ status, json: async () => body });
}

function shapeOf(value: unknown): string[] {
  return Object.keys(value as Record<string, unknown>).sort();
}

describe('discovery services', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('uses the mock service unless the data source says api', () => {
    expect(discoveryDataSource()).toBe('mock');
    expect(getDiscoveryService()).toBe(mockDiscoveryService);
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_DISCOVERY', 'api');
    expect(getDiscoveryService()).toBe(apiDiscoveryService);
  });

  it('mock returns the ApiResponse envelope with origin simulated', async () => {
    const response = await mockDiscoveryService.sendInterview('proj_demo_a', { action: 'start', locale: 'en' });
    expect(response.ok).toBe(true);
    if (!response.ok) return;
    expect(response.origin).toBe('simulated');
    expect(response.requestId).toMatch(/^mock_/);
    expect(shapeOf(response.data)).toEqual(['finished', 'problem', 'progress', 'reply', 'userMessage']);
  });

  it('mock never throws: a missing problem is an ApiError NOT_FOUND', async () => {
    const response = await mockDiscoveryService.getProblem('nothing_here');
    expect(response).toMatchObject({ ok: false, error: { code: 'NOT_FOUND' } });
  });

  it('api and mock return the same envelope keys', async () => {
    const mock = await mockDiscoveryService.getFeasibility('p1', { scenario: 'go' });
    vi.stubGlobal('fetch', respond(200, { ok: true, origin: 'simulated', requestId: 'req_1', data: (mock as { data: unknown }).data }));
    const api = await apiDiscoveryService.getFeasibility('p1', { scenario: 'go' });
    expect(shapeOf(api)).toEqual(shapeOf(mock));
    expect(shapeOf((api as { data: unknown }).data)).toEqual(shapeOf((mock as { data: unknown }).data));
  });

  it('posts interview messages to the discovery endpoint', async () => {
    const fetchMock = respond(200, { ok: true, origin: 'ai', requestId: 'req_1', data: { reply: { id: 'm1' } } });
    vi.stubGlobal('fetch', fetchMock);
    await apiDiscoveryService.sendInterview('proj 1', { action: 'answer', text: 'hi there friend', locale: 'ar' });
    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe('http://localhost:8000/api/projects/proj%201/interview/messages');
    expect(init.method).toBe('POST');
    expect(JSON.parse(init.body)).toEqual({ action: 'answer', text: 'hi there friend', locale: 'ar' });
  });

  it('reads the base URL from NEXT_PUBLIC_API_BASE_URL', async () => {
    vi.stubEnv('NEXT_PUBLIC_API_BASE_URL', 'https://talia.example');
    const fetchMock = respond(200, { ok: true, origin: 'computed', requestId: 'r', data: [] });
    vi.stubGlobal('fetch', fetchMock);
    await apiDiscoveryService.getProblemVersions('p1');
    expect(fetchMock.mock.calls[0][0]).toBe('https://talia.example/api/projects/p1/problem/versions');
  });

  it('uses PUT with the version for edits and POST for approval', async () => {
    const fetchMock = respond(200, { ok: true, origin: 'user', requestId: 'r', data: { version: 2 } });
    vi.stubGlobal('fetch', fetchMock);
    await apiDiscoveryService.updateProblem('p1', { version: 1, decisionMaker: 'Director' });
    await apiDiscoveryService.approveProblem('p1');
    expect(fetchMock.mock.calls[0][1].method).toBe('PUT');
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({ version: 1, decisionMaker: 'Director' });
    expect(fetchMock.mock.calls[1][0]).toMatch(/\/problem\/approve$/);
  });

  it('passes the server error envelope through unchanged', async () => {
    const envelope = { ok: false, requestId: 'r', error: { code: 'UNKNOWN', message: 'The AI service did not answer.', details: { retry: true } } };
    vi.stubGlobal('fetch', respond(503, envelope));
    expect(await apiDiscoveryService.getProblem('p1')).toEqual(envelope);
  });

  it('maps network failures and non-JSON answers to UNKNOWN with a retry hint', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('fetch failed')));
    expect(await apiDiscoveryService.getInterview('p1')).toMatchObject({ ok: false, error: { code: 'UNKNOWN', details: { retry: true, network: true } } });
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ status: 502, json: async () => { throw new Error('html'); } }));
    expect(await apiDiscoveryService.getInterview('p1')).toMatchObject({ ok: false, error: { code: 'UNKNOWN', details: { status: 502 } } });
  });
});

describe('feasibility query', () => {
  it('builds the scenario, locale and refresh parameters', () => {
    expect(feasibilityQuery({})).toBe('');
    expect(feasibilityQuery({ scenario: 'no_go' })).toBe('?scenario=no_go');
    expect(feasibilityQuery({ locale: 'ar', refresh: true })).toBe('?locale=ar&refresh=true');
  });
});
