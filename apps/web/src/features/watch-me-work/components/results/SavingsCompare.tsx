'use client';
/**
 * SavingsCompare — the weekly saving the calculator estimated next to the one the test run
 * supports. Two separate figures, each labelled; never blended. WBS 4.6.2. Owner: Member 4.
 */
import { useLocale, useTranslations } from 'next-intl';
import type { ResultNumbers } from '../../services/results';

export function SavingsCompare({ numbers: n }: { numbers: ResultNumbers }) {
  const t = useTranslations('wmw.results.savings');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 2 });
  return (
    <section aria-labelledby="wmw-savings-compare" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-savings-compare" className="font-semibold">
        {t('title')}
      </h2>
      <dl className="grid grid-cols-2 gap-3">
        <div data-testid="savings-estimated">
          <dt className="text-xs text-muted">{t('estimated')}</dt>
          <dd className="text-xl font-bold tabular-nums">
            {n.estimatedWeeklySavingsHours != null ? t('hoursPerWeek', { h: fmt.format(n.estimatedWeeklySavingsHours) }) : '—'}
          </dd>
          <dd className="text-xs text-muted">{t('estimatedNote')}</dd>
        </div>
        <div data-testid="savings-measured">
          <dt className="text-xs text-muted">{n.simulated ? t('simulatedLabel') : t('measuredLabel')}</dt>
          <dd className="text-xl font-bold tabular-nums">{t('hoursPerWeek', { h: fmt.format(n.measuredWeeklySavingsHours) })}</dd>
          <dd className="text-xs text-muted">{t('measuredNote')}</dd>
        </div>
      </dl>
    </section>
  );
}
