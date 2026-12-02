'use client';
/**
 * WorkflowTable — P13 list: name · category · status · analysis progress · est. savings.
 * Owner: Member 4. Row action "Open" goes to the step that matches the workflow status.
 */
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import type { Workflow } from '@/contracts/watch-me-work';
import { estimateWeeklyHours, nextRoute, STATUS_PROGRESS } from '../../services/savings';
import { SavingsChip } from './SavingsChip';

const STATUS_TONE: Record<Workflow['status'], string> = {
  draft: 'text-muted-foreground',
  input_ready: 'text-primary',
  analyzing: 'text-primary',
  analyzed: 'text-primary',
  needs_info: 'text-warning',
  automation_proposed: 'text-warning',
  testing: 'text-primary',
  approved: 'text-success',
  not_feasible: 'text-muted-foreground',
  rejected: 'text-destructive',
};

export interface WorkflowTableProps {
  workflows: Workflow[];
}

export function WorkflowTable({ workflows }: WorkflowTableProps) {
  const t = useTranslations('wmw');
  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="w-full min-w-[720px] border-collapse text-sm">
        <thead className="bg-muted text-xs text-muted-foreground">
          <tr>
            <th scope="col" className="px-3 py-2 text-start font-semibold">{t('workspace.colName')}</th>
            <th scope="col" className="px-3 py-2 text-start font-semibold">{t('workspace.colCategory')}</th>
            <th scope="col" className="px-3 py-2 text-start font-semibold">{t('workspace.colStatus')}</th>
            <th scope="col" className="px-3 py-2 text-start font-semibold">{t('workspace.colProgress')}</th>
            <th scope="col" className="px-3 py-2 text-start font-semibold">{t('workspace.colSavings')}</th>
            <th scope="col" className="px-3 py-2"><span className="sr-only">{t('workspace.open')}</span></th>
          </tr>
        </thead>
        <tbody>
          {workflows.map((w) => {
            const pct = STATUS_PROGRESS[w.status];
            return (
              <tr key={w.id} className="border-t border-border align-middle">
                <td className="px-3 py-2.5">
                  <Link href={nextRoute(w)} className="font-medium hover:underline" dir="auto">
                    {w.name}
                  </Link>
                  {w.applications.length > 0 && (
                    <div className="text-xs text-muted-foreground" dir="auto">{w.applications.join(' · ')}</div>
                  )}
                </td>
                <td className="px-3 py-2.5">{t(`category.${w.category}`)}</td>
                <td className="px-3 py-2.5">
                  <span className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border border-border px-2 py-0.5 text-xs font-medium ${STATUS_TONE[w.status]}`}>
                    <span aria-hidden className="size-2 rounded-full bg-current" />
                    {t(`status.${w.status}`)}
                  </span>
                </td>
                <td className="px-3 py-2.5">
                  <div
                    role="progressbar"
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={pct}
                    aria-label={t('workspace.progressLabel', { percent: pct })}
                    className="h-2 w-28 overflow-hidden rounded-full bg-muted"
                  >
                    <div className="h-full rounded-full bg-primary" style={{ width: `${pct}%` }} />
                  </div>
                </td>
                <td className="px-3 py-2.5">
                  <SavingsChip hours={estimateWeeklyHours(w)} />
                </td>
                <td className="px-3 py-2.5 text-end">
                  <Link
                    href={nextRoute(w)}
                    className="rounded-md border border-input px-3 py-1 text-xs font-medium hover:border-primary focus-visible:outline focus-visible:outline-2"
                  >
                    {t('workspace.open')}
                  </Link>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
