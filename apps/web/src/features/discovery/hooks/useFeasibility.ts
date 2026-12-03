'use client';

import { useLocale } from 'next-intl';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { Locale } from '@/contracts/common';
import type { FeasibilityResult } from '@/contracts/feasibility';
import { afterFeasibilityAssessed } from '../lib/project-stages';
import { discoveryDataSource, getDiscoveryService } from '../services/discovery.service';
import { getProjectRepository } from '../services/project-repository';
import type { FeasibilityScenario } from '../types';
import type { DiscoveryFailure } from './errors';

export type FeasibilityStatus = 'loading' | 'ready' | 'needsApproval' | 'error';

async function markStageDone(projectId: string) {
  try {
    const repository = getProjectRepository();
    const project = await repository.get(projectId);
    if (!project || project.stages.feasibility === 'done') return;
    await repository.update(projectId, afterFeasibilityAssessed(project));
  } catch {
    return;
  }
}

export function useFeasibility(projectId: string) {
  const service = useMemo(() => getDiscoveryService(), []);
  const mode = useMemo(() => discoveryDataSource(), []);
  const locale = useLocale() as Locale;
  const [scenario, setScenario] = useState<FeasibilityScenario | undefined>(undefined);
  const [data, setData] = useState<FeasibilityResult | null>(null);
  const [status, setStatus] = useState<FeasibilityStatus>('loading');
  const [error, setError] = useState<DiscoveryFailure | null>(null);
  const [rerunning, setRerunning] = useState(false);
  const active = useRef(true);
  const latest = useRef(0);

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  const load = useCallback(
    async (refresh: boolean) => {
      const call = latest.current + 1;
      latest.current = call;
      if (refresh) setRerunning(true);
      else setStatus('loading');
      const response = await service.getFeasibility(projectId, { scenario, locale, refresh });
      if (!active.current || latest.current !== call) return;
      setRerunning(false);
      if (!response.ok) {
        setError(response.error);
        setStatus(response.error.details?.needsApproval ? 'needsApproval' : 'error');
        return;
      }
      setError(null);
      setData(response.data);
      setStatus('ready');
      if (!scenario) await markStageDone(projectId);
    },
    [service, projectId, scenario, locale],
  );

  useEffect(() => {
    load(false);
  }, [load]);

  return {
    data,
    status,
    error,
    mode,
    scenario,
    rerunning,
    actions: {
      reload: () => load(false),
      rerun: () => load(true),
      chooseScenario: (value: FeasibilityScenario) => setScenario(value),
    },
  };
}
