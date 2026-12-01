'use client';

import { useTranslations } from 'next-intl';
import type { ProblemStatement } from '@/contracts/discovery';
import { chipClass } from '../shared/styles';

export const STATUS_STYLE: Record<ProblemStatement['status'], string> = {
  draft: 'border-border bg-muted text-muted-foreground',
  approved: 'border-emerald-600/50 bg-emerald-50 text-emerald-800',
  needs_review: 'border-amber-600/60 bg-amber-50 text-amber-900',
};

export interface VersionBadgeProps {
  version: number;
  status: ProblemStatement['status'];
}

export function VersionBadge({ version, status }: VersionBadgeProps) {
  const t = useTranslations('discovery.problem');
  return (
    <span className="inline-flex flex-wrap items-center gap-2">
      <span className={`${chipClass} border-border bg-card`}>{t('version', { version })}</span>
      <span className={`${chipClass} ${STATUS_STYLE[status]}`} data-testid="problem-status">
        {t(`status.${status}`)}
      </span>
    </span>
  );
}
