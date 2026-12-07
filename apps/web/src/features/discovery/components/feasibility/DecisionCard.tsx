'use client';

import { useTranslations } from 'next-intl';
import { CheckCircle2, HelpCircle, XCircle } from 'lucide-react';
import type { FeasibilityResult } from '@/contracts/feasibility';
import type { DiscoveryOrigin } from '../../types';
import { AiBadge } from '../shared/AiBadge';
import { cardClass } from '../shared/styles';
import { DECISION_STYLE } from './statusStyles';
import { LtrRuns } from '../shared/LtrRuns';

const DECISION_ICON = { go: CheckCircle2, no_go: XCircle, needs_more_data: HelpCircle } as const;

export interface DecisionCardProps {
  decision: FeasibilityResult['decision'];
  suggestedTask: FeasibilityResult['suggestedTask'];
  recommendedBaseline: string;
  origin: DiscoveryOrigin;
}

export function DecisionCard({ decision, suggestedTask, recommendedBaseline, origin }: DecisionCardProps) {
  const t = useTranslations('discovery');
  const Icon = DECISION_ICON[decision];
  return (
    <section className={`${cardClass} flex flex-col gap-4`} aria-labelledby="feasibility-decision">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="feasibility-decision" className="text-base font-semibold">
          {t('feasibility.decisionTitle')}
        </h2>
        <AiBadge origin={origin} />
      </div>
      <div className={`flex items-start gap-3 rounded-lg border-2 p-4 ${DECISION_STYLE[decision]}`} data-testid="feasibility-decision">
        <Icon aria-hidden="true" className="mt-0.5 size-7 shrink-0" />
        <div className="min-w-0">
          <p className="text-2xl font-bold tracking-tight">{t(`feasibility.decision.${decision}`)}</p>
          <p className="mt-1 text-sm">{t(`feasibility.decisionHint.${decision}`)}</p>
        </div>
      </div>
      <dl className="grid gap-3 text-sm">
        <div>
          <dt className="font-semibold">{t('feasibility.suggestedTask')}</dt>
          <dd className="text-muted">{t(`aiTasks.${suggestedTask}`)}</dd>
        </div>
        <div>
          <dt className="font-semibold">{t('feasibility.recommendedBaseline')}</dt>
          <dd className="text-muted [unicode-bidi:plaintext]"><LtrRuns text={recommendedBaseline} /></dd>
        </div>
      </dl>
    </section>
  );
}
