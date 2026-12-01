'use client';

import { useTranslations } from 'next-intl';
import { cardClass } from '../shared/styles';

export interface MissingInfoListProps {
  items: string[];
}

export function MissingInfoList({ items }: MissingInfoListProps) {
  const t = useTranslations('discovery.interview');
  return (
    <section className={cardClass} aria-labelledby="missing-info-title">
      <h2 id="missing-info-title" className="mb-1 text-sm font-semibold">
        {t('missingTitle')}
      </h2>
      {items.length ? (
        <ul className="list-disc ps-5 text-sm text-amber-800">
          {items.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="text-sm text-muted-foreground">{t('nothingMissing')}</p>
      )}
    </section>
  );
}
