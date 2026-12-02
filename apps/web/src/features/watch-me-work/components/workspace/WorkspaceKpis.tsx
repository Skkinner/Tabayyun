'use client';
/** WorkspaceKpis — workflows, estimated hours saved per week, approved automations. Owner: M4. */
import { useLocale, useTranslations } from 'next-intl';
import type { Workflow } from '@/contracts/watch-me-work';
import { estimateWeeklyHours } from '../../services/savings';

export interface WorkspaceKpisProps {
  workflows: Workflow[];
}

export function WorkspaceKpis({ workflows }: WorkspaceKpisProps) {
  const t = useTranslations('wmw.workspace');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 1 });
  const hours = workflows
    .filter((w) => w.status !== 'not_feasible' && w.status !== 'rejected')
    .reduce((sum, w) => sum + (estimateWeeklyHours(w) ?? 0), 0);
  const items = [
    { label: t('kpiWorkflows'), value: fmt.format(workflows.length) },
    { label: t('kpiHoursSaved'), value: hours ? `≈ ${fmt.format(hours)}` : '—' },
    { label: t('kpiApproved'), value: fmt.format(workflows.filter((w) => w.status === 'approved').length) },
  ];
  return (
    <dl className="grid gap-3 sm:grid-cols-3">
      {items.map((k) => (
        <div key={k.label} className="rounded-xl border border-border bg-card px-4 py-3">
          <dd className="text-2xl font-bold tabular-nums">{k.value}</dd>
          <dt className="mt-1 text-xs text-muted-foreground">{k.label}</dt>
        </div>
      ))}
    </dl>
  );
}
