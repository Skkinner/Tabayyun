'use client';

import Link from 'next/link';
import { createTranslator, useTranslations } from 'next-intl';
import type { Locale } from '@/contracts/common';
import { errorKey } from '../../hooks/errors';
import { useReport } from '../../hooks/useReport';
import { formatDate } from '../../lib/format';
import ar from '../../messages/ar.json';
import en from '../../messages/en.json';
import type { EvidenceItem } from '../../types';
import { AiBadge } from '../shared/AiBadge';
import { EmptyBlock, ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { cardClass, chipClass, primaryButtonClass, secondaryButtonClass } from '../shared/styles';
import { ReportApproveBar } from './ReportApproveBar';
import { ReportContents } from './ReportContents';
import { ReportExportButton } from './ReportExportButton';
import { ReportLangToggle } from './ReportLangToggle';
import { ReportSection } from './ReportSection';
import './report-print.css';

export function reportTranslator(locale: Locale) {
  const report = (locale === 'ar' ? ar.report : en.report) as typeof en.report;
  return createTranslator({ locale, messages: { report } });
}

export function ReportPreview({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const report = useReport(projectId);
  const { data, evidence, status, language, pending } = report;
  const busy = pending !== null || status === 'loading';
  const writing = pending === 'generate' ? (
    <p role="status" aria-live="polite" className="mb-3 text-sm text-muted">
      {t('report.writing')}
    </p>
  ) : null;
  const actions = (
    <>
      <ReportLangToggle value={language} onChange={report.actions.setLanguage} disabled={busy} />
      {status === 'ready' ? <ReportExportButton disabled={busy} /> : null}
      {status === 'ready' ? (
        <button type="button" className={secondaryButtonClass} disabled={busy} onClick={report.actions.generate}>
          {t('report.rewrite')}
        </button>
      ) : null}
    </>
  );
  const header = (
    <div className="print:hidden">
      <PageHeader eyebrow={t('report.eyebrow')} actions={actions} />
    </div>
  );

  if (status === 'needsApproval' || status === 'needsFeasibility') {
    const approval = status === 'needsApproval';
    return (
      <div data-report-root>
        {header}
        <EmptyBlock
          title={t(approval ? 'report.needsApprovalTitle' : 'report.needsFeasibilityTitle')}
          body={t(approval ? 'report.needsApprovalBody' : 'report.needsFeasibilityBody')}
          action={
            <Link href={`/projects/${projectId}/${approval ? 'problem' : 'feasibility'}`} className={primaryButtonClass}>
              {t(approval ? 'report.goToProblem' : 'report.goToFeasibility')}
            </Link>
          }
        />
      </div>
    );
  }
  if (status === 'needsReport') {
    return (
      <div data-report-root>
        {header}
        {writing}
        {report.actionError ? <ErrorBlock message={t(errorKey(report.actionError))} onRetry={report.actions.retry} /> : null}
        <EmptyBlock
          title={t('report.needsReportTitle')}
          body={t('report.needsReportBody')}
          action={
            <button type="button" className={primaryButtonClass} disabled={busy} onClick={report.actions.generate}>
              {t('report.write')}
            </button>
          }
        />
      </div>
    );
  }
  if (status === 'error') {
    return (
      <div data-report-root>
        {header}
        <ErrorBlock message={t(errorKey(report.error))} onRetry={report.actions.reload} />
      </div>
    );
  }
  if (status === 'loading' || !data || !evidence) {
    return (
      <div data-report-root>
        {header}
        {writing}
        <LoadingBlock lines={8} />
      </div>
    );
  }

  const rt = reportTranslator(data.locale);
  const items: Record<string, EvidenceItem> = {};
  for (const item of evidence.items) items[item.id] = item;
  const titles: Record<string, string> = {};
  for (const section of data.sections) titles[section.key] = section.title;
  const dir = data.locale === 'ar' ? 'rtl' : 'ltr';
  return (
    <div data-report-root className="flex flex-col gap-4" aria-busy={busy}>
      {header}
      {writing}
      {report.actionError ? <ErrorBlock message={t(errorKey(report.actionError))} onRetry={report.actions.retry} /> : null}
      <div className="grid gap-4 laptop:grid-cols-[14rem_minmax(0,1fr)] print:block">
        <aside className="print:hidden laptop:sticky laptop:top-4 laptop:self-start">
          <div className={cardClass}>
            <ReportContents sections={data.sections} locale={data.locale} />
          </div>
        </aside>
        <div className="flex min-w-0 flex-col gap-4">
          <ReportApproveBar
            report={data}
            grounding={evidence.grounding}
            sectionTitles={titles}
            approving={pending === 'approve'}
            busy={busy}
            onApprove={report.actions.approve}
          />
          <article lang={data.locale} dir={dir} data-testid="report-article" className={`${cardClass} report-article flex flex-col gap-5`}>
            <header className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <p className="font-display text-xl font-bold text-text">{rt('report.title')}</p>
                <p className="mt-1 text-xs text-muted">
                  {rt('report.writtenOn', { date: formatDate(data.generatedAt, data.locale) })}
                  {data.approvedAt ? ` · ${rt('report.approvedOn', { date: formatDate(data.approvedAt, data.locale) })}` : ''}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <span className={`${chipClass} ${data.status === 'approved' ? 'border-primary/40 bg-accent text-accent-foreground' : 'border-border bg-background text-muted'}`}>
                  {rt(data.status === 'approved' ? 'report.status.approved' : 'report.status.draft')}
                </span>
                <AiBadge origin={data.origin} />
              </div>
            </header>
            {data.sections.map((section) => (
              <ReportSection key={section.key} section={section} evidence={items} sourcesLabel={rt('report.sources')} />
            ))}
          </article>
        </div>
      </div>
    </div>
  );
}
