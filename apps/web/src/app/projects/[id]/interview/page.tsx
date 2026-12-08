import { getTranslations } from 'next-intl/server';
import { ModuleShell } from '@/components/layout/ModuleShell';
import { InterviewScreen } from '@/features/discovery';

export default async function InterviewPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const t = await getTranslations('discovery');
  return (
    <ModuleShell title={t('interview.title')} description={t('interview.description')}>
      <InterviewScreen projectId={id} />
    </ModuleShell>
  );
}
