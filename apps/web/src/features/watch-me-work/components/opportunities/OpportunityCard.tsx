'use client';
/**
 * OpportunityCard — one proposed automation: title, feasibility, steps covered. Selecting a
 * card drives the calculator and the lists below. WBS 4.5.1. Owner: Member 4.
 */
import { useTranslations } from 'next-intl';
import type { AutomationOpportunity } from '@/contracts/watch-me-work';

export interface OpportunityCardProps {
  opportunity: AutomationOpportunity;
  selected: boolean;
  onSelect(id: string): void;
}

export const FEASIBILITY_CLS: Record<AutomationOpportunity['feasibility'], string> = {
  high: 'bg-success/15 text-success',
  medium: 'bg-accent text-accent-foreground',
  low: 'bg-warning/15 text-warning',
  not_feasible: 'bg-error/15 text-error',
};

export function OpportunityCard({ opportunity: o, selected, onSelect }: OpportunityCardProps) {
  const t = useTranslations('wmw.opportunities');
  return (
    <button
      type="button"
      aria-pressed={selected}
      onClick={() => onSelect(o.id)}
      className={`flex w-full flex-col gap-2 rounded-lg border p-4 text-start ${
        selected ? 'border-primary ring-1 ring-primary' : 'border-border hover:border-primary'
      }`}
    >
      <span className="flex flex-wrap items-center gap-2">
        <span className={`rounded-full px-2 py-0.5 text-xs font-semibold ${FEASIBILITY_CLS[o.feasibility]}`}>
          {t(`feasibility.${o.feasibility}`)}
        </span>
        <span className="text-xs text-muted">{t('stepsCovered', { count: o.stepIds.length })}</span>
      </span>
      <span dir="auto" className="font-semibold">
        {o.title}
      </span>
    </button>
  );
}
