'use client';

import { useTranslations } from 'next-intl';
import type { ProblemStatement } from '@/contracts/discovery';
import { chipClass } from '../shared/styles';

export const STATUS_STYLE: Record<ProblemStatement['status'], string> = {
  draft: 'border-border bg-background text-muted',
  approved: 'border-primary/50 bg-accent text-accent-foreground',
  needs_review: 'border-warning/60 bg-warning/10 text-warning',
};

export interface VersionBadgeProps {
  version: number;
  status: ProblemStatement['status'];
}

export function VersionBadge({ version, status }: VersionBadgeProps) {
  const t = useTranslations('discovery.problem');
  return (
    <span className="inline-flex flex-wrap items-center gap-2">
      <span className={`${chipClass} border-border bg-surface`} data-testid="problem-version">
        {t('version', { version })}
      </span>
      <span className={`${chipClass} ${STATUS_STYLE[status]}`} data-testid="problem-status">
        {t(`status.${status}`)}
      </span>
    </span>
  );
}
