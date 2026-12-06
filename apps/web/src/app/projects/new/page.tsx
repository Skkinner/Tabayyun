import { getTranslations } from 'next-intl/server';
import { ModuleShell } from '@/components/layout/ModuleShell';
import { NewProjectScreen } from '@/features/discovery';

export default async function NewProjectPage() {
  const t = await getTranslations('discovery');
  return (
    <ModuleShell title={t('newProject.title')} description={t('newProject.description')}>
      <NewProjectScreen />
    </ModuleShell>
  );
}
