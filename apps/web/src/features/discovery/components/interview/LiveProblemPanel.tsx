'use client';

import { useTranslations } from 'next-intl';
import type { ProblemStatement } from '@/contracts/discovery';
import { PANEL_ORDER, REQUIRED_FIELDS } from '../../lib/problem-fields';
import type { FieldName } from '../../types';
import { AiBadge } from '../shared/AiBadge';
import { cardClass } from '../shared/styles';

export interface LiveProblemPanelProps {
  problem: ProblemStatement | null;
  highlighted: FieldName[];
}

export function FieldValue({ name, problem }: { name: FieldName; problem: ProblemStatement | null }) {
  const t = useTranslations('discovery');
  const value = problem ? problem[name] : undefined;
  if (name === 'potentialAiTask') {
    if (!value || value === 'unknown') return <span className="text-muted-foreground italic">{t('common.notCaptured')}</span>;
    return <span>{t(`aiTasks.${value as string}`)}</span>;
  }
  if (Array.isArray(value)) {
    if (value.length === 0) return <span className="text-muted-foreground italic">{t('common.notCaptured')}</span>;
    return (
      <ul className="list-disc ps-5">
        {value.map((item) => (
          <li key={item} dir="auto">
            {item}
          </li>
        ))}
      </ul>
    );
  }
  if (!value) return <span className="text-muted-foreground italic">{t('common.notCaptured')}</span>;
  return <span dir="auto">{value as string}</span>;
}

export function LiveProblemPanel({ problem, highlighted }: LiveProblemPanelProps) {
  const t = useTranslations('discovery');
  const highlightedLabels = highlighted.map((name) => t(`fields.${name}`)).join(', ');

  return (
    <aside className={`${cardClass} flex flex-col gap-3`} aria-labelledby="live-problem-title">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="live-problem-title" className="text-base font-semibold">
          {t('interview.panelTitle')}
        </h2>
        <AiBadge origin={problem?.origin} />
      </div>
      <p className="sr-only" aria-live="polite">
        {highlighted.length ? t('interview.updatedAnnouncement', { fields: highlightedLabels }) : ''}
      </p>
      <dl className="flex flex-col gap-1">
        {PANEL_ORDER.map((name) => (
          <div
            key={name}
            data-field={name}
            data-highlighted={highlighted.includes(name) ? 'true' : undefined}
            className={`rounded-md px-2 py-1.5 text-sm transition-colors duration-700 ${highlighted.includes(name) ? 'bg-accent' : ''}`}
          >
            <dt className="text-xs font-semibold text-muted-foreground">
              {t(`fields.${name}`)}
              {REQUIRED_FIELDS.includes(name) ? null : <span className="font-normal"> · {t('common.optional')}</span>}
            </dt>
            <dd className="mt-0.5">
              <FieldValue name={name} problem={problem} />
            </dd>
          </div>
        ))}
      </dl>
    </aside>
  );
}
