'use client';

import { useLocale, useTranslations } from 'next-intl';
import type { ModelEvaluation } from '@/contracts/feasibility';
import { formatNumber, formatSigned } from '../../lib/format';
import { modelRows, primaryMetric } from '../../lib/model-metrics';
import { cardClass, chipClass } from '../shared/styles';

export interface MetricsTableProps {
  evaluations: ModelEvaluation[];
}

export function MetricsTable({ evaluations }: MetricsTableProps) {
  const t = useTranslations('discovery.feasibility');
  const locale = useLocale();
  const metric = primaryMetric(evaluations);
  const rows = modelRows(evaluations);
  return (
    <section className={cardClass} aria-labelledby="feasibility-metrics">
      <h2 id="feasibility-metrics" className="mb-3 text-base font-semibold">
        {t('metricsTable')}
      </h2>
      <div className="overflow-x-auto rounded-lg border border-border">
        <table className="w-full text-sm">
          <thead className="bg-background text-xs text-muted">
            <tr>
              <th scope="col" className="px-3 py-2 text-start font-semibold">
                {t('column.model')}
              </th>
              {metric === 'F1' ? (
                <th scope="col" className="px-3 py-2 text-end font-semibold">
                  {t('column.f1')}
                </th>
              ) : (
                <>
                  <th scope="col" className="px-3 py-2 text-end font-semibold">
                    {t('column.mae')}
                  </th>
                  <th scope="col" className="px-3 py-2 text-end font-semibold">
                    {t('column.mape')}
                  </th>
                </>
              )}
              <th scope="col" className="px-3 py-2 text-end font-semibold">
                {t('column.delta')}
              </th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.model} className="border-t border-border" data-model={row.model}>
                <th scope="row" className="px-3 py-2 text-start font-medium" title={row.label}>
                  <span className="inline-flex flex-wrap items-center gap-2">
                    {t(`model.${row.model}`)}
                    {row.isBaseline ? <span className={`${chipClass} border-primary/30 bg-primary/10 text-primary`}>{t('baseline')}</span> : null}
                    {row.isBest ? <span className={`${chipClass} border-primary/40 bg-accent text-accent-foreground`}>{t('best')}</span> : null}
                    {row.illustrative ? (
                      <span className={`${chipClass} border-warning/50 text-warning`}>{t('illustrative')}</span>
                    ) : (
                      <span className={`${chipClass} border-border text-muted`}>{t('measured')}</span>
                    )}
                  </span>
                </th>
                {metric === 'F1' ? (
                  <td className="px-3 py-2 text-end tabular-nums">{formatNumber(row.f1, locale)}</td>
                ) : (
                  <>
                    <td className="px-3 py-2 text-end tabular-nums">{formatNumber(row.mae, locale)}</td>
                    <td className="px-3 py-2 text-end tabular-nums">{row.mape === undefined ? '—' : `${formatNumber(row.mape, locale)}%`}</td>
                  </>
                )}
                <td className="px-3 py-2 text-end tabular-nums" dir="ltr">
                  {row.isBaseline ? '—' : formatSigned(row.delta, locale)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
