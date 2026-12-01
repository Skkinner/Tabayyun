'use client';

import { useTranslations } from 'next-intl';
import { errorKey } from '../../hooks/errors';
import { useFeasibility } from '../../hooks/useFeasibility';
import { AiBadge } from '../shared/AiBadge';
import { ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { cardClass, chipClass } from '../shared/styles';

const CRITERION_STYLE = { pass: 'text-emerald-700', warn: 'text-amber-800', fail: 'text-destructive' };

export function FeasibilityPreview({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const feasibility = useFeasibility(projectId);
  const result = feasibility.data;
  if (feasibility.status === 'error') return <ErrorBlock message={t(errorKey(feasibility.error))} onRetry={feasibility.actions.reload} />;
  if (!result) return <LoadingBlock />;
  return (
    <div>
      <PageHeader eyebrow="2.5" title={t('feasibility.title')} description={t('feasibility.pending')} actions={<AiBadge origin={result.origin} />} />
      <div className={`${cardClass} flex flex-col gap-3`}>
        <p>
          <span className={`${chipClass} border-border text-base font-bold`}>{t(`feasibility.decision.${result.decision}`)}</span>
        </p>
        <h2 className="text-sm font-semibold">{t('feasibility.criteria')}</h2>
        <ul className="flex flex-col gap-1 text-sm">
          {result.criteria.map((criterion) => (
            <li key={criterion.key}>
              <b className={CRITERION_STYLE[criterion.status]}>{t(`feasibility.criterionStatus.${criterion.status}`)}</b> · {criterion.note}
            </li>
          ))}
        </ul>
        <p className="text-sm">
          <b>{t('feasibility.ruleAlternative')}:</b> {result.ruleAlternative}
        </p>
      </div>
    </div>
  );
}
