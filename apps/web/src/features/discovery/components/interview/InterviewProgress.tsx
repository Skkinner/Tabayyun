'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import type { InterviewProgress as Progress } from '../../types';
import { primaryButtonClass, secondaryButtonClass } from '../shared/styles';

export interface InterviewProgressProps {
  progress: Progress | null;
  finished: boolean;
  finishing: boolean;
  canFinish: boolean;
  onFinish: () => void;
  reviewHref: string;
}

export function InterviewProgress({ progress, finished, finishing, canFinish, onFinish, reviewHref }: InterviewProgressProps) {
  const t = useTranslations('discovery.interview');
  const percent = progress ? Math.round((progress.filled / progress.required) * 100) : 0;
  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-3">
      {progress ? (
        <>
          <div
            className="h-2 min-w-40 flex-1 overflow-hidden rounded-full bg-border"
            role="progressbar"
            aria-valuemin={0}
            aria-valuemax={progress.required}
            aria-valuenow={progress.filled}
            aria-label={t('progress', { filled: progress.filled, required: progress.required })}
          >
            <div className="h-full rounded-full bg-primary transition-[width] duration-500" style={{ width: `${percent}%` }} />
          </div>
          <span className="text-sm font-medium">{t('progress', { filled: progress.filled, required: progress.required })}</span>
          <span className="text-sm text-muted-foreground">{t('turns', { used: progress.userTurns, max: progress.maxTurns })}</span>
        </>
      ) : null}
      <div className="flex flex-wrap items-center gap-2">
        {finished ? (
          <Link href={reviewHref} className={primaryButtonClass}>
            {t('review')}
          </Link>
        ) : null}
        <button type="button" className={secondaryButtonClass} onClick={onFinish} disabled={!canFinish || finished}>
          {finishing ? t('finishing') : t('finish')}
        </button>
      </div>
    </div>
  );
}
