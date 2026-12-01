'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { Locale } from '@/contracts/common';
import type { DiagnosticReport } from '@/contracts/feasibility';
import { getDiscoveryService } from '../services/discovery.service';
import type { DiscoveryFailure } from './errors';

export function useReport(projectId: string, locale: Locale) {
  const service = useMemo(() => getDiscoveryService(), []);
  const [data, setData] = useState<DiagnosticReport | null>(null);
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');
  const [error, setError] = useState<DiscoveryFailure | null>(null);
  const active = useRef(true);

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  const load = useCallback(async () => {
    setStatus('loading');
    const response = await service.getReport(projectId, locale);
    if (!active.current) return;
    if (!response.ok) {
      setError(response.error);
      setStatus('error');
      return;
    }
    setData(response.data);
    setStatus('ready');
  }, [service, projectId, locale]);

  useEffect(() => {
    load();
  }, [load]);

  return { data, status, error, actions: { reload: load } };
}
