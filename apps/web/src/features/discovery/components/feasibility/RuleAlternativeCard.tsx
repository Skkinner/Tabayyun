'use client';

import { useTranslations } from 'next-intl';
import type { FeasibilityResult } from '@/contracts/feasibility';
import { cardClass, chipClass } from '../shared/styles';
import { CRITERION_STYLE } from './statusStyles';
import { LtrRuns } from '../shared/LtrRuns';

export interface RuleAlternativeCardProps {
  ruleAlternative: string;
  status?: FeasibilityResult['criteria'][number]['status'];
}

export function RuleAlternativeCard({ ruleAlternative, status }: RuleAlternativeCardProps) {
  const t = useTranslations('discovery.feasibility');
  return (
    <section className={`${cardClass} border-s-4 border-s-primary`} aria-labelledby="feasibility-rule">
      <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
        <h2 id="feasibility-rule" className="text-base font-semibold">
          {t('ruleAlternative')}
        </h2>
        {status ? <span className={`${chipClass} ${CRITERION_STYLE[status]}`}>{t(`criterionStatus.${status}`)}</span> : null}
      </div>
      <p className="mb-2 text-xs text-muted">{t('ruleAlternativeHint')}</p>
      <p className="text-sm [unicode-bidi:plaintext]"><LtrRuns text={ruleAlternative} /></p>
    </section>
  );
}
