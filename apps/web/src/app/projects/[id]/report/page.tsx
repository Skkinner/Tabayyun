import { getTranslations } from 'next-intl/server';
import { ModuleShell } from '@/components/layout/ModuleShell';
import { ReportPreview } from '@/features/discovery';

export default async function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const t = await getTranslations('discovery');
  return (
    <ModuleShell title={t('report.title')} description={t('report.description')}>
      <ReportPreview projectId={id} />
    </ModuleShell>
  );
}
