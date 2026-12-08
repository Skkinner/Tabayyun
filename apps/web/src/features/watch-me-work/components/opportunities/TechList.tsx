'use client';
/** TechList — technology, what the employee must provide, and what the automation produces. WBS 4.5.1. Owner: Member 4. */
import { useTranslations } from 'next-intl';
import type { AutomationOpportunity } from '@/contracts/watch-me-work';

export interface TechListProps {
  opportunity: Pick<AutomationOpportunity, 'technology' | 'requiredInputs' | 'expectedOutputs'>;
}

export function TechList({ opportunity: o }: TechListProps) {
  const t = useTranslations('wmw.opportunities.tech');
  return (
    <section aria-labelledby="wmw-tech-title" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-tech-title" className="font-semibold">
        {t('title')}
      </h2>
      {o.technology.length > 0 && (
        <ul aria-label={t('technology')} className="flex flex-wrap gap-2">
          {o.technology.map((x) => (
            <li key={x} dir="ltr" className="rounded-md bg-muted/15 px-2 py-0.5 font-mono text-xs">
              {x}
            </li>
          ))}
        </ul>
      )}
      <div className="grid gap-3 tablet:grid-cols-2">
        {(['requiredInputs', 'expectedOutputs'] as const).map((k) => (
          <div key={k}>
            <h3 className="text-xs font-semibold uppercase tracking-wide text-muted">{t(k)}</h3>
            <ul className="mt-1 list-inside list-disc text-sm">
              {o[k].length ? (
                o[k].map((x) => (
                  <li key={x} dir="auto">
                    {x}
                  </li>
                ))
              ) : (
                <li className="list-none text-muted">—</li>
              )}
            </ul>
          </div>
        ))}
      </div>
    </section>
  );
}
