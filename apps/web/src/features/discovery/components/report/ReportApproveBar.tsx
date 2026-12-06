'use client';

import { useLocale, useTranslations } from 'next-intl';
import type { Locale } from '@/contracts/common';
import type { DiagnosticReport } from '@/contracts/feasibility';
import { formatDate } from '../../lib/format';
import type { GroundingResult } from '../../types';
import { cardClass, primaryButtonClass } from '../shared/styles';

export interface ReportApproveBarProps {
  report: DiagnosticReport;
  grounding: GroundingResult;
  sectionTitles: Record<string, string>;
  approving: boolean;
  busy: boolean;
  onApprove: () => void;
}

export function ReportApproveBar({ report, grounding, sectionTitles, approving, busy, onApprove }: ReportApproveBarProps) {
  const t = useTranslations('discovery.report');
  const locale = useLocale() as Locale;
  const approved = report.status === 'approved';
  const blocked = !grounding.passed;
  return (
    <div
      role="region"
      aria-label={t('approve')}
      data-testid="report-approve-bar"
      className={`${cardClass} flex flex-col gap-3 print:hidden ${blocked ? 'border-error/60' : approved ? 'border-primary/50' : ''}`}
    >
      {blocked ? (
        <div role="alert" className="flex flex-col gap-1 text-sm">
          <p className="font-semibold text-error">{t('groundingFailed')}</p>
          {grounding.ungrounded.length ? <p className="text-text">{t('ungrounded', { numbers: grounding.ungrounded.join(', ') })}</p> : null}
          {grounding.unknownRefs.length ? <p className="text-text">{t('unknownRefs', { ids: grounding.unknownRefs.join(', ') })}</p> : null}
          {grounding.sectionsWithoutEvidence.length ? (
            <p className="text-text">
              {t('withoutEvidence', { sections: grounding.sectionsWithoutEvidence.map((key) => sectionTitles[key] ?? key).join(', ') })}
            </p>
          ) : null}
        </div>
      ) : (
        <p role="status" className="text-sm font-medium text-primary">
          {t('groundingPassed', { count: grounding.numbersChecked })}
        </p>
      )}
      <div className="flex flex-wrap items-center justify-between gap-3">
        {approved ? (
          <p className="text-sm font-semibold text-text" data-testid="report-approved-at">
            {t('approvedOn', { date: formatDate(report.approvedAt, locale) })}
          </p>
        ) : (
          <p className="text-xs text-muted">{t('approveHint')}</p>
        )}
        {approved ? null : (
          <button type="button" className={primaryButtonClass} disabled={blocked || busy} onClick={onApprove}>
            {approving ? t('approving') : t('approve')}
          </button>
        )}
      </div>
    </div>
  );
}
