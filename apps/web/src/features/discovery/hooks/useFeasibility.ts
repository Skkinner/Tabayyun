'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { FeasibilityResult } from '@/contracts/feasibility';
import { getDiscoveryService } from '../services/discovery.service';
import type { FeasibilityScenario } from '../types';
import type { DiscoveryFailure } from './errors';

export function useFeasibility(projectId: string, scenario?: FeasibilityScenario) {
  const service = useMemo(() => getDiscoveryService(), []);
  const [data, setData] = useState<FeasibilityResult | null>(null);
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
    const response = await service.getFeasibility(projectId, scenario);
    if (!active.current) return;
    if (!response.ok) {
      setError(response.error);
      setStatus('error');
      return;
    }
    setData(response.data);
    setStatus('ready');
  }, [service, projectId, scenario]);

  useEffect(() => {
    load();
  }, [load]);

  return { data, status, error, actions: { reload: load } };
}
