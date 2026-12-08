'use client';

import { useTranslations } from 'next-intl';
import type { DiagnosticReport } from '@/contracts/feasibility';

export interface ReportContentsProps {
  sections: DiagnosticReport['sections'];
  locale: DiagnosticReport['locale'];
}

export function sectionAnchor(key: string): string {
  return `report-section-${key}`;
}

export function ReportContents({ sections, locale }: ReportContentsProps) {
  const t = useTranslations('discovery.report');
  return (
    <nav aria-label={t('contents')} className="print:hidden">
      <h2 className="mb-2 text-xs font-medium uppercase tracking-wider text-muted">{t('contents')}</h2>
      <ol className="flex flex-col gap-1 text-sm" lang={locale} dir={locale === 'ar' ? 'rtl' : 'ltr'}>
        {sections.map((section) => (
          <li key={section.key}>
            <a href={`#${sectionAnchor(section.key)}`} className="block rounded-md px-2 py-1 text-text hover:bg-accent focus-visible:outline-2 focus-visible:outline-ring">
              {section.title}
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}
