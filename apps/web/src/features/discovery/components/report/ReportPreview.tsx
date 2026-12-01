'use client';

import { useLocale, useTranslations } from 'next-intl';
import type { Locale } from '@/contracts/common';
import { errorKey } from '../../hooks/errors';
import { useReport } from '../../hooks/useReport';
import { AiBadge } from '../shared/AiBadge';
import { ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { cardClass } from '../shared/styles';

export function ReportPreview({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const locale = useLocale() as Locale;
  const report = useReport(projectId, locale);
  if (report.status === 'error') return <ErrorBlock message={t(errorKey(report.error))} onRetry={report.actions.reload} />;
  if (!report.data) return <LoadingBlock />;
  return (
    <div>
      <PageHeader eyebrow="2.6" title={t('report.title')} description={t('report.pending')} actions={<AiBadge origin={report.data.origin} />} />
      <article className={`${cardClass} flex flex-col gap-4`} dir={report.data.locale === 'ar' ? 'rtl' : 'ltr'}>
        {report.data.sections.map((section) => (
          <section key={section.key}>
            <h2 className="text-base font-semibold">{section.title}</h2>
            <p className="text-sm">{section.body}</p>
          </section>
        ))}
      </article>
    </div>
  );
}
