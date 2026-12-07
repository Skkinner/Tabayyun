'use client';

import { useRouter } from 'next/navigation';
import type { NewProjectInput } from '@/contracts/project';
import { useCreateProject } from '../../hooks/useCreateProject';
import { NewProjectForm } from './NewProjectForm';

export function NewProjectScreen() {
  const router = useRouter();
  const creator = useCreateProject();

  async function submit(input: NewProjectInput, demo?: 'A' | 'C') {
    const id = await creator.actions.create(input, demo);
    if (id) router.push(`/projects/${id}/interview`);
  }

  return <NewProjectForm onSubmit={submit} submitting={creator.status === 'submitting'} failed={creator.status === 'error'} />;
}
