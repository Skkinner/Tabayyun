/**
 * WMW API mode uses the shared client (lib/api.ts, WBS 1.3.3): NEXT_PUBLIC_API_BASE_URL for the
 * address and NEXT_PUBLIC_DATA_SOURCE_WMW for the mock/API switch.
 */
import { afterEach, describe, expect, it, vi } from 'vitest';

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
  vi.resetModules();
});

const ok = (data: unknown) =>
  new Response(JSON.stringify({ ok: true, data, origin: 'computed', requestId: 'r1' }), {
    status: 200,
    headers: { 'Content-Type': 'application/json' },
  });

describe('wmwApiService', () => {
  it('calls NEXT_PUBLIC_API_BASE_URL with JSON bodies and query strings', async () => {
    vi.stubEnv('NEXT_PUBLIC_API_BASE_URL', 'http://api.test/');
    const fetchMock = vi.fn(async () => ok([]));
    vi.stubGlobal('fetch', fetchMock);
    const { wmwApiService } = await import('../services/wmw.api');

    await wmwApiService.listWorkflows('analyzed');
    await wmwApiService.decideScript('scr_1', 'approved', '  fine  ');
    const calls = fetchMock.mock.calls as unknown as [string, RequestInit][];
    expect(calls[0][0]).toBe('http://api.test/api/workflows?status=analyzed');
    expect(calls[1][0]).toBe('http://api.test/api/scripts/scr_1/decision');
    expect(calls[1][1].method).toBe('POST');
    expect(JSON.parse(String(calls[1][1].body))).toEqual({ decision: 'approved', note: 'fine' });
    expect(wmwApiService.screenshotUrl('wf 1', 'shot')).toBe('http://api.test/api/workflows/wf%201/screenshots/shot');
  });

  it('reports an unreachable server as an error envelope instead of throwing', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => Promise.reject(new TypeError('offline'))));
    const { wmwApiService } = await import('../services/wmw.api');
    const res = await wmwApiService.getWorkflow('wf_x');
    expect(res.ok).toBe(false);
  });

  it('switches with NEXT_PUBLIC_DATA_SOURCE_WMW (default mock)', async () => {
    let svc = await import('../services/wmw.service');
    expect(svc.wmwDataSource()).toBe('mock');
    vi.stubEnv('NEXT_PUBLIC_DATA_SOURCE_WMW', 'api');
    vi.resetModules();
    svc = await import('../services/wmw.service');
    expect(svc.wmwDataSource()).toBe('api');
    const { wmwApiService } = await import('../services/wmw.api');
    expect(await svc.getWmwService()).toBe(wmwApiService);
  });
});
