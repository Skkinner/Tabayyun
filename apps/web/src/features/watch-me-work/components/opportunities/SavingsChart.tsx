'use client';
/**
 * SavingsChart — the estimate as stat tiles (daily · weekly · monthly · annual manual hours, and
 * the hours saved) plus one weekly bar split into "saved" and "still manual". Every figure is
 * labelled as an estimate until a sandbox run measures it. WBS 4.5.1. Owner: Member 4.
 */
import { useLocale, useTranslations } from 'next-intl';
import type { SavingsEstimate } from '../../services/savings';
import { WEEKS_PER_MONTH } from '../../services/savings';

export interface SavingsChartProps {
  estimate: SavingsEstimate;
  reductionPct: number;
}

export function SavingsChart({ estimate, reductionPct }: SavingsChartProps) {
  const t = useTranslations('wmw.opportunities.chart');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 2 });
  const h = (x: number) => t('hours', { h: fmt.format(x) });
  const share = reductionPct / 100;
  const tiles = [
    { key: 'daily', manual: estimate.dailyManualHours, saved: estimate.dailyManualHours * share },
    { key: 'weekly', manual: estimate.weeklyManualHours, saved: estimate.weeklySavingsHours },
    { key: 'monthly', manual: estimate.monthlyManualHours, saved: estimate.weeklySavingsHours * WEEKS_PER_MONTH },
    { key: 'annual', manual: estimate.annualManualHours, saved: estimate.annualSavingsHours },
  ] as const;
  const saved = estimate.weeklySavingsHours;
  const left = Math.max(0, estimate.weeklyManualHours - saved);
  const savedPct = estimate.weeklyManualHours > 0 ? (saved / estimate.weeklyManualHours) * 100 : 0;

  return (
    <section aria-labelledby="wmw-savings-title" className="flex flex-col gap-3">
      <h2 id="wmw-savings-title" className="flex flex-wrap items-center gap-2 font-semibold">
        {t('title')}
        <span className="rounded-full bg-warning/15 px-2 py-0.5 text-xs font-semibold text-warning">{t('estimate')}</span>
      </h2>
      <dl className="grid grid-cols-2 gap-3 laptop:grid-cols-4">
        {tiles.map((k) => (
          <div
            key={k.key}
            data-testid={`kpi-${k.key}`}
            className={`rounded-xl border px-4 py-3 ${k.key === 'weekly' ? 'border-primary' : 'border-border'}`}
          >
            <dt className="text-xs text-muted">{t(`period.${k.key}`)}</dt>
            <dd className="text-2xl font-bold tabular-nums">{h(k.manual)}</dd>
            <dd className="text-xs text-success">{t('saved', { h: fmt.format(Math.round(k.saved * 100) / 100) })}</dd>
          </div>
        ))}
      </dl>

      <figure className="flex flex-col gap-2">
        <figcaption className="text-sm text-muted">{t('barCaption')}</figcaption>
        <div
          role="img"
          aria-label={t('barLabel', { saved: fmt.format(saved), left: fmt.format(Math.round(left * 100) / 100) })}
          className="flex h-6 w-full gap-0.5 overflow-hidden rounded"
        >
          {saved > 0 && <div title={t('legendSaved')} style={{ width: `${savedPct}%` }} className="h-full rounded-s bg-primary" />}
          {left > 0 && <div title={t('legendLeft')} style={{ width: `${100 - savedPct}%` }} className="h-full rounded-e bg-muted/30" />}
        </div>
        <ul className="flex flex-wrap gap-4 text-xs">
          <li className="flex items-center gap-1.5">
            <span aria-hidden className="size-3 rounded-sm bg-primary" />
            {t('legendSaved')}: <span className="font-semibold tabular-nums">{h(saved)}</span>
          </li>
          <li className="flex items-center gap-1.5">
            <span aria-hidden className="size-3 rounded-sm bg-muted/30" />
            {t('legendLeft')}: <span className="font-semibold tabular-nums">{h(Math.round(left * 100) / 100)}</span>
          </li>
        </ul>
      </figure>
    </section>
  );
}
