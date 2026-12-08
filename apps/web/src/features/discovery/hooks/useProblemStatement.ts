'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { ProblemStatement } from '@/contracts/discovery';
import { afterProblemApproved, afterProblemEditedPostApproval } from '../lib/project-stages';
import { getDiscoveryService } from '../services/discovery.service';
import { getProjectRepository } from '../services/project-repository';
import type { ProblemPatch, ProblemVersion } from '../types';
import type { DiscoveryFailure } from './errors';

export type ProblemStatus = 'loading' | 'ready' | 'empty' | 'error';

async function updateProject(change: 'approved' | 'edited', projectId: string) {
  try {
    const repository = getProjectRepository();
    const project = await repository.get(projectId);
    if (!project) return;
    const patch = change === 'approved' ? afterProblemApproved(project) : afterProblemEditedPostApproval(project);
    await repository.update(projectId, patch);
  } catch {
    return;
  }
}

export function useProblemStatement(projectId: string) {
  const service = useMemo(() => getDiscoveryService(), []);
  const [problem, setProblem] = useState<ProblemStatement | null>(null);
  const [versions, setVersions] = useState<ProblemVersion[]>([]);
  const [status, setStatus] = useState<ProblemStatus>('loading');
  const [error, setError] = useState<DiscoveryFailure | null>(null);
  const [busy, setBusy] = useState<'saving' | 'approving' | null>(null);
  const active = useRef(true);

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  const refreshVersions = useCallback(async () => {
    const response = await service.getProblemVersions(projectId);
    if (active.current && response.ok) setVersions(response.data);
  }, [service, projectId]);

  const refresh = useCallback(async () => {
    const response = await service.getProblem(projectId);
    if (!active.current) return;
    if (response.ok) setProblem(response.data);
    await refreshVersions();
  }, [service, projectId, refreshVersions]);

  const load = useCallback(async () => {
    setStatus('loading');
    setError(null);
    const response = await service.getProblem(projectId);
    if (!active.current) return;
    if (!response.ok) {
      if (response.error.code === 'NOT_FOUND') {
        setStatus('empty');
        return;
      }
      setError(response.error);
      setStatus('error');
      return;
    }
    setProblem(response.data);
    await refreshVersions();
    setStatus('ready');
  }, [service, projectId, refreshVersions]);

  useEffect(() => {
    load();
  }, [load]);

  const saveField = useCallback(
    async (patch: ProblemPatch): Promise<ProblemStatement | null> => {
      const before = problem;
      setBusy('saving');
      setError(null);
      const response = await service.updateProblem(projectId, { ...patch, version: before?.version });
      if (!active.current) return null;
      setBusy(null);
      if (!response.ok) {
        setError(response.error);
        if (response.error.details?.conflict) await refresh();
        return null;
      }
      setProblem(response.data);
      await refreshVersions();
      if (before && before.status === 'approved' && response.data.version > before.version) await updateProject('edited', projectId);
      return response.data;
    },
    [service, projectId, problem, refresh, refreshVersions],
  );

  const approve = useCallback(async (): Promise<ProblemStatement | null> => {
    setBusy('approving');
    setError(null);
    const response = await service.approveProblem(projectId);
    if (!active.current) return null;
    setBusy(null);
    if (!response.ok) {
      setError(response.error);
      return null;
    }
    setProblem(response.data);
    await refreshVersions();
    await updateProject('approved', projectId);
    return response.data;
  }, [service, projectId, refreshVersions]);

  return {
    data: { problem, versions },
    status,
    error,
    busy,
    actions: { saveField, approve, reload: load, dismissError: () => setError(null) },
  };
}
