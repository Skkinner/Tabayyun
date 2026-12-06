'use client';
/**
 * AnalysisProgress — live progress while the analysis runs, from the platform event stream
 * (useAgentEvents, scoped to the workflow). Only this run's workflow_analysis events count: those
 * stamped after the analysis started. The server's step text is shown in English only; the
 * Arabic UI shows the translated count and percentage. WBS 5.4.1. Owner: Member 4.
 */
import { useLocale, useTranslations } from 'next-intl';
import { dataSource } from '@/lib/api';
import { useAgentEvents } from '@/lib/sse';

/** Allowed clock difference between the API's event times and this browser. */
const SKEW_MS = 2000;

export function AnalysisProgress({ workflowId, since }: { workflowId: string; since: number }) {
  const t = useTranslations('wmw.analysis.progress');
  const locale = useLocale();
  const { events } = useAgentEvents({ workflowId }, { source: dataSource('wmw'), history: 20 });
  // Newest first from the hook; oldest first here.
  const run = events
    .filter((e) => e.agent === 'workflow_analysis' && Date.parse(e.at) >= since - SKEW_MS)
    .reverse();
  const percent = Math.round(Math.min(1, Math.max(0, ...run.map((e) => e.progress ?? 0))) * 100);
  const latest = run.at(-1);

  return (
    <div className="flex flex-col gap-2">
      <div
        role="progressbar"
        aria-label={t('label')}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
        className="h-2 overflow-hidden rounded-full bg-muted/20"
      >
        <div className="h-full bg-primary transition-[width] duration-300" style={{ width: `${percent}%` }} />
      </div>
      <p className="text-xs text-muted" aria-live="polite">
        {run.length ? t('done', { count: run.length, percent }) : t('waiting')}
      </p>
      {locale === 'en' && latest && (
        <p dir="ltr" className="text-xs" data-testid="analysis-progress-step">
          {latest.action}
        </p>
      )}
    </div>
  );
}
