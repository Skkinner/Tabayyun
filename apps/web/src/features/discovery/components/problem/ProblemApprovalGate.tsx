'use client';

import Link from 'next/link';
import { useLocale, useTranslations } from 'next-intl';
import type { ProblemStatement } from '@/contracts/discovery';
import { formatDate } from '../../lib/format';
import type { FieldName } from '../../types';
import { primaryButtonClass, warningPanelClass } from '../shared/styles';

export interface ProblemApprovalGateProps {
  problem: ProblemStatement;
  missingMandatory: FieldName[];
  editing: boolean;
  approving: boolean;
  onApprove: () => void;
  dataHref: string;
}

export function ProblemApprovalGate({ problem, missingMandatory, editing, approving, onApprove, dataHref }: ProblemApprovalGateProps) {
  const t = useTranslations('discovery');
  const locale = useLocale();

  if (problem.status === 'approved') {
    return (
      <section className="flex flex-col gap-3 rounded-[10px] border border-primary/40 bg-accent p-4 text-sm" aria-labelledby="approval-title">
        <h2 id="approval-title" className="font-semibold">
          {t('problem.status.approved')}
        </h2>
        <p>
          {t('problem.approvedOn', { date: formatDate(problem.approvedAt, locale) })} {t('problem.approvedEditNote')}
        </p>
        <Link href={dataHref} className={primaryButtonClass}>
          {t('problem.continueToData')}
        </Link>
      </section>
    );
  }

  const missingCount = problem.missingInformation?.length ?? 0;
  const blocked = missingMandatory.length > 0 || editing;
  return (
    <section className={warningPanelClass} aria-labelledby="approval-title">
      <h2 id="approval-title" className="text-sm font-semibold">
        {t('problem.approvalTitle')}
      </h2>
      <p className="mb-3 mt-1 text-sm">{t('problem.approvalQuestion')}</p>
      {missingMandatory.length > 0 ? (
        <p className="mb-3 text-sm font-medium" role="alert">
          {t('problem.mandatoryMissing', { fields: missingMandatory.map((name) => t(`fields.${name}`)).join(locale === 'ar' ? '، ' : ', ') })}
        </p>
      ) : missingCount > 0 ? (
        <p className="mb-3 text-sm">{t('problem.missingWarning', { count: missingCount })}</p>
      ) : null}
      {editing ? <p className="mb-3 text-sm font-medium">{t('problem.finishEditing')}</p> : null}
      <button type="button" className={primaryButtonClass} onClick={onApprove} disabled={blocked || approving}>
        {approving ? t('problem.approving') : t('problem.approve')}
      </button>
    </section>
  );
}
