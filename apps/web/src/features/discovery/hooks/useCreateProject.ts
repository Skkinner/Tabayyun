'use client';

import { useState } from 'react';
import type { NewProjectInput } from '@/contracts/project';
import { afterProjectCreated } from '../lib/project-stages';
import { getProjectRepository } from '../services/project-repository';

export function useCreateProject() {
  const [status, setStatus] = useState<'idle' | 'submitting' | 'error'>('idle');

  async function create(input: NewProjectInput, demo?: 'A' | 'C'): Promise<string | null> {
    setStatus('submitting');
    try {
      const repository = getProjectRepository();
      const created = await repository.create(input);
      const patch = demo ? { ...afterProjectCreated(created), demo } : afterProjectCreated(created);
      await repository.update(created.id, patch);
      setStatus('idle');
      return created.id;
    } catch {
      setStatus('error');
      return null;
    }
  }

  return { status, actions: { create } };
}
