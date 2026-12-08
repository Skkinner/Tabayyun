'use client';
/**
 * DurationCompare — time per day by hand vs by the script, scaled from the test batch to the
 * daily volume. The script time is measured in the sandbox (or simulated) and labelled so;
 * the manual time comes from the user's inputs. WBS 4.6.2. Owner: Member 4.
 */
import { useLocale, useTranslations } from 'next-intl';
import type { ResultNumbers } from '../../services/results';

export function DurationCompare({ numbers: n }: { numbers: ResultNumbers }) {
  const t = useTranslations('wmw.results.duration');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 2 });
  const tiles = [
    { key: 'manual', value: t('minPerDay', { m: fmt.format(n.manualMinPerDay) }), note: t('manualNote', { s: fmt.format(n.manualSecPerItem) }) },
    {
      key: 'automated',
      value: t('minPerDay', { m: fmt.format(n.automatedMinPerDay) }),
      note: `${n.simulated ? t('simulated') : t('measured')} · ${t('perItem', { s: fmt.format(n.automatedSecPerItem) })}`,
    },
    { key: 'validated', value: `${fmt.format(n.matched)}/${fmt.format(n.items)}`, note: t('rowsMatched') },
  ];
  return (
    <dl className="grid gap-3 tablet:grid-cols-3">
      {tiles.map((k) => (
        <div key={k.key} data-testid={`duration-${k.key}`} className="rounded-lg border bg-surface border-border px-4 py-3">
          <dt className="text-xs text-muted">{t(k.key)}</dt>
          <dd className="text-2xl font-bold tabular-nums">{k.value}</dd>
          <dd className="text-xs text-muted">{k.note}</dd>
        </div>
      ))}
    </dl>
  );
}
