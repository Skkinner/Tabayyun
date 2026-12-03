import { getTranslations } from 'next-intl/server';
import { ModuleShell } from '@/components/layout/ModuleShell';
import { FeasibilityScreen } from '@/features/discovery';

export default async function FeasibilityPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const t = await getTranslations('discovery');
  return (
    <ModuleShell title={t('feasibility.title')} description={t('feasibility.description')}>
      <FeasibilityScreen projectId={id} />
    </ModuleShell>
  );
}
