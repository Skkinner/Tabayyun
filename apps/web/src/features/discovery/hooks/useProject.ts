'use client';

import { useCallback, useEffect, useState } from 'react';
import type { Project } from '@/contracts/project';
import { getProjectRepository } from '../services/project-repository';

export function useProject(projectId: string) {
  const [project, setProject] = useState<Project | undefined>(undefined);
  const [status, setStatus] = useState<'loading' | 'ready' | 'error'>('loading');

  const load = useCallback(async () => {
    setStatus('loading');
    try {
      setProject(await getProjectRepository().get(projectId));
      setStatus('ready');
    } catch {
      setProject(undefined);
      setStatus('error');
    }
  }, [projectId]);

  useEffect(() => {
    load();
  }, [load]);

  return { data: project, status, actions: { reload: load } };
}
