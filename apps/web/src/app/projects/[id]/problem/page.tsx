import { getTranslations } from 'next-intl/server';
import { ModuleShell } from '@/components/layout/ModuleShell';
import { ProblemScreen } from '@/features/discovery';

export default async function ProblemPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const t = await getTranslations('discovery');
  return (
    <ModuleShell title={t('problem.title')} description={t('problem.description')}>
      <ProblemScreen projectId={id} />
    </ModuleShell>
  );
}
