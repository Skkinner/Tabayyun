'use client';
/** ResultsSummary — the outcome in one block: status, what was automated, test verdict. WBS 4.6.2. Owner: Member 4. */
import { CheckCircle2, XCircle } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { AutomationOpportunity, AutomationTestResult, Workflow } from '@/contracts/watch-me-work';

export interface ResultsSummaryProps {
  workflow: Workflow;
  opportunity: AutomationOpportunity | null;
  run: AutomationTestResult | null;
  scriptVersion: number;
}

export function ResultsSummary({ workflow, opportunity, run, scriptVersion }: ResultsSummaryProps) {
  const t = useTranslations('wmw.results.summary');
  const ts = useTranslations('wmw.status');
  const approved = workflow.status === 'approved';
  return (
    <section
      aria-labelledby="wmw-results-summary"
      className={`flex flex-col gap-2 rounded-lg border p-4 ${approved ? 'border-success bg-success/10' : 'border-error bg-error/10'}`}
    >
      <h2 id="wmw-results-summary" className="flex flex-wrap items-center gap-2 text-lg font-semibold">
        {approved ? <CheckCircle2 aria-hidden className="size-5 text-success" /> : <XCircle aria-hidden className="size-5 text-error" />}
        <span data-testid="results-status">{ts(workflow.status)}</span>
      </h2>
      {opportunity && (
        <p dir="auto" className="text-sm">
          {opportunity.title}
        </p>
      )}
      <p className="text-sm text-muted">
        {run
          ? t('verdict', {
              version: scriptVersion,
              matched: Math.max(0, run.rowsCompared - run.mismatches),
              total: run.rowsCompared,
            })
          : t('noRun', { version: scriptVersion })}
      </p>
    </section>
  );
}
