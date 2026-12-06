'use client';

import { useTranslations } from 'next-intl';
import type { FeasibilityResult } from '@/contracts/feasibility';
import { cardClass, chipClass } from '../shared/styles';
import { CRITERION_MARK, CRITERION_STYLE } from './statusStyles';
import { LtrRuns } from '../shared/LtrRuns';

export interface ReadinessChecklistProps {
  criteria: FeasibilityResult['criteria'];
}

export function ReadinessChecklist({ criteria }: ReadinessChecklistProps) {
  const t = useTranslations('discovery.feasibility');
  return (
    <section className={cardClass} aria-labelledby="feasibility-criteria">
      <h2 id="feasibility-criteria" className="mb-3 text-base font-semibold">
        {t('criteria')}
      </h2>
      <ul className="flex flex-col divide-y divide-border">
        {criteria.map((item) => (
          <li key={item.key} className="flex flex-col gap-1 py-2.5 first:pt-0 last:pb-0" data-criterion={item.key}>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-semibold">{t(`criterion.${item.key}`)}</span>
              <span className={`${chipClass} ${CRITERION_STYLE[item.status]}`}>
                <span aria-hidden="true">{CRITERION_MARK[item.status]}</span>
                {t(`criterionStatus.${item.status}`)}
              </span>
            </div>
            <p className="text-sm text-muted [unicode-bidi:plaintext]"><LtrRuns text={item.note} /></p>
          </li>
        ))}
      </ul>
    </section>
  );
}
