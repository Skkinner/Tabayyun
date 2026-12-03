'use client';

import { useLocale, useTranslations } from 'next-intl';
import { Bar, BarChart, CartesianGrid, Cell, LabelList, ResponsiveContainer, XAxis, YAxis } from 'recharts';
import type { ModelEvaluation } from '@/contracts/feasibility';
import { formatNumber } from '../../lib/format';
import { modelRows, primaryMetric } from '../../lib/model-metrics';
import { EmptyBlock } from '../shared/StateViews';
import { cardClass } from '../shared/styles';

export interface ModelComparisonChartProps {
  evaluations: ModelEvaluation[];
}

interface ValueLabelProps {
  x?: number | string;
  y?: number | string;
  width?: number | string;
  height?: number | string;
  value?: unknown;
}

function valueLabel(rtl: boolean) {
  return function ValueLabel({ x = 0, y = 0, width = 0, height = 0, value }: ValueLabelProps) {
    const start = Number(x);
    const end = start + Number(width);
    const left = Math.min(start, end);
    const right = Math.max(start, end);
    return (
      <text
        x={rtl ? left - 6 : right + 6}
        y={Number(y) + Number(height) / 2}
        textAnchor={rtl ? 'end' : 'start'}
        dominantBaseline="central"
        fill="rgb(var(--color-text))"
        fontSize={12}
      >
        {value === undefined || value === null || typeof value === 'boolean' ? '' : String(value)}
      </text>
    );
  };
}

function barColor(isBaseline: boolean, isBest: boolean): string {
  if (isBaseline) return 'rgb(var(--color-muted))';
  if (isBest) return 'rgb(var(--color-primary))';
  return 'color-mix(in srgb, rgb(var(--color-primary)) 55%, rgb(var(--color-surface)))';
}

export function ModelComparisonChart({ evaluations }: ModelComparisonChartProps) {
  const t = useTranslations('discovery.feasibility');
  const locale = useLocale();
  const rtl = locale === 'ar';
  if (!evaluations.length) {
    return <EmptyBlock title={t('noModelsTitle')} body={t('noModelsBody')} />;
  }
  const metric = primaryMetric(evaluations);
  const rows = modelRows(evaluations).map((row) => ({
    name: t(`model.${row.model}`),
    value: row.value,
    shown: formatNumber(row.value, locale),
    isBaseline: row.isBaseline,
    isBest: row.isBest,
  }));
  const summary = rows.map((row) => `${row.name} ${row.shown}`).join(', ');
  const height = rows.length * 44 + 40;
  return (
    <section className={cardClass} aria-labelledby="feasibility-models">
      <h2 id="feasibility-models" className="text-base font-semibold">
        {t('models')}
      </h2>
      <p className="mb-3 text-xs text-muted">{metric === 'F1' ? t('modelsHintF1') : t('modelsHintMae')}</p>
      <figure role="img" aria-label={t('chartLabel', { metric, values: summary })} className="m-0" style={{ height, direction: 'ltr' }}>
        <ResponsiveContainer width="100%" height={height} initialDimension={{ width: 640, height }}>
          <BarChart data={rows} layout="vertical" margin={{ top: 4, right: rtl ? 8 : 44, bottom: 4, left: rtl ? 44 : 8 }}>
            <CartesianGrid horizontal={false} stroke="rgb(var(--color-border))" />
            <XAxis type="number" reversed={rtl} tick={{ fill: 'rgb(var(--color-muted))', fontSize: 12 }} stroke="rgb(var(--color-border))" />
            <YAxis
              type="category"
              dataKey="name"
              orientation={rtl ? 'right' : 'left'}
              width={112}
              tick={{ fill: 'rgb(var(--color-text))', fontSize: 12 }}
              stroke="rgb(var(--color-border))"
            />
            <Bar dataKey="value" radius={4} isAnimationActive={false}>
              {rows.map((row) => (
                <Cell key={row.name} fill={barColor(row.isBaseline, row.isBest)} />
              ))}
              <LabelList dataKey="shown" content={valueLabel(rtl)} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </figure>
    </section>
  );
}
