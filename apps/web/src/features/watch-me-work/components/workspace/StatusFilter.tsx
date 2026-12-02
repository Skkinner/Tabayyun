'use client';
/** StatusFilter — filter the workspace by workflow status. Owner: M4. */
import { useId } from 'react';
import { useTranslations } from 'next-intl';
import type { WorkflowStatus } from '../../services/wmw.service';

export const STATUSES: WorkflowStatus[] = [
  'draft',
  'input_ready',
  'analyzing',
  'analyzed',
  'needs_info',
  'automation_proposed',
  'testing',
  'approved',
  'not_feasible',
  'rejected',
];

export interface StatusFilterProps {
  value: WorkflowStatus | 'all';
  onChange(v: WorkflowStatus | 'all'): void;
}

export function StatusFilter({ value, onChange }: StatusFilterProps) {
  const t = useTranslations('wmw');
  const id = useId();
  return (
    <div className="flex items-center gap-2 text-sm">
      <label htmlFor={id} className="text-muted-foreground">
        {t('workspace.filterLabel')}
      </label>
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value as WorkflowStatus | 'all')}
        className="rounded-md border border-input bg-background px-2 py-1.5 focus-visible:ring-2 focus-visible:ring-ring"
      >
        <option value="all">{t('workspace.filterAll')}</option>
        {STATUSES.map((s) => (
          <option key={s} value={s}>
            {t(`status.${s}`)}
          </option>
        ))}
      </select>
    </div>
  );
}
