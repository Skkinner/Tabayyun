'use client';

import { useTranslations } from 'next-intl';
import { cardClass } from '../shared/styles';
import { LtrRuns } from '../shared/LtrRuns';

export interface NextStepsProps {
  limitations: string[];
  nextSteps: string[];
}

function List({ items, empty, ordered }: { items: string[]; empty: string; ordered?: boolean }) {
  if (!items.length) return <p className="text-sm text-muted">{empty}</p>;
  const className = `flex flex-col gap-1.5 ps-5 text-sm ${ordered ? 'list-decimal' : 'list-disc'}`;
  const children = items.map((item) => (
    <li key={item} className="[unicode-bidi:plaintext]">
      <LtrRuns text={item} />
    </li>
  ));
  return ordered ? <ol className={className}>{children}</ol> : <ul className={className}>{children}</ul>;
}

export function NextSteps({ limitations, nextSteps }: NextStepsProps) {
  const t = useTranslations('discovery.feasibility');
  return (
    <div className="grid gap-4 tablet:grid-cols-2">
      <section className={cardClass} aria-labelledby="feasibility-limitations">
        <h2 id="feasibility-limitations" className="mb-3 text-base font-semibold">
          {t('limitations')}
        </h2>
        <List items={limitations} empty={t('nothingListed')} />
      </section>
      <section className={cardClass} aria-labelledby="feasibility-next">
        <h2 id="feasibility-next" className="mb-3 text-base font-semibold">
          {t('nextSteps')}
        </h2>
        <List items={nextSteps} empty={t('nothingListed')} ordered />
      </section>
    </div>
  );
}
