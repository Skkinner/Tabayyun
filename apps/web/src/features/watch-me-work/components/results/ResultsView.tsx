'use client';
/**
 * ResultsView — P18 /automations/[id]/results: what was automated, how well, and what next.
 * Estimated and measured (or simulated) savings are shown side by side, never mixed; approval
 * history and downloads at the end. Before a decision it points back to the lab.
 * WBS 4.6.2. Owner: Member 4.
 */
import { Lightbulb } from 'lucide-react';
import Link from 'next/link';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { AutomationOpportunity, AutomationScript, AutomationTestResult, Workflow } from '@/contracts/watch-me-work';
import { recommendations, resultNumbers, resultsReport } from '../../services/results';
import { getWmwService, type ApprovalRecord } from '../../services/wmw.service';
import { EmptyState, ErrorState, OriginBadge, Skeleton } from '../states';
import { ApprovalHistory } from './ApprovalHistory';
import { BeforeAfterWorkflow } from './BeforeAfterWorkflow';
import { Downloads } from './Downloads';
import { DurationCompare } from './DurationCompare';
import { ResultsSummary } from './ResultsSummary';
import { SavingsCompare } from './SavingsCompare';
import { ValidationTable } from './ValidationTable';

type Load =
  | { state: 'loading' }
  | { state: 'error'; code: ErrorCode }
  | { state: 'pending'; workflow: Workflow }
  | {
      state: 'ready';
      workflow: Workflow;
      script: AutomationScript;
      run: AutomationTestResult | null;
      opportunity: AutomationOpportunity | null;
      history: ApprovalRecord[];
      origin: string;
    };

export function ResultsView({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw');
  const tr = useTranslations('wmw.results');
  const [load, setLoad] = useState<Load>({ state: 'loading' });

  const fetchAll = useCallback(async () => {
    setLoad({ state: 'loading' });
    const svc = await getWmwService();
    const [w, lab] = await Promise.all([svc.getWorkflow(workflowId), svc.getLab(workflowId)]);
    if (!w.ok) return setLoad({ state: 'error', code: w.error.code });
    if (!lab.ok) return setLoad({ state: 'error', code: lab.error.code });
    const decided = w.data.status === 'approved' || w.data.status === 'rejected';
    if (!decided || !lab.data.script) return setLoad({ state: 'pending', workflow: w.data });
    const opp = await svc.getOpportunities(workflowId);
    setLoad({
      state: 'ready',
      workflow: w.data,
      script: lab.data.script,
      run: lab.data.lastRun ?? null,
      opportunity: opp.ok ? (opp.data[0] ?? null) : null,
      history: lab.data.history,
      origin: lab.data.lastRun?.simulated ? 'simulated' : lab.origin,
    });
  }, [workflowId]);

  useEffect(() => {
    void fetchAll();
  }, [fetchAll]);

  const view = load.state === 'ready' ? load : null;
  const numbers = useMemo(
    () => (view?.run ? resultNumbers(view.run, view.workflow.frequency, view.opportunity) : null),
    [view],
  );
  const next = useMemo(() => (view?.run ? recommendations(view.run, view.opportunity?.risks ?? []) : []), [view]);
  const labHref = `/automations/${encodeURIComponent(workflowId)}/test`;

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label={t('input.breadcrumb')} className="text-sm text-muted">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        {load.state === 'ready' || load.state === 'pending' ? (
          <Link href={labHref} dir="auto" className="hover:underline">
            {load.workflow.name}
          </Link>
        ) : (
          <span>{workflowId}</span>
        )}
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span>{t('routes.results')}</span>
      </nav>

      <header className="flex flex-col gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {tr('heading')} {view && <OriginBadge origin={view.origin} />}
        </h1>
        {view && (
          <p dir="auto" className="text-sm font-semibold">
            {view.workflow.name}
          </p>
        )}
      </header>

      {load.state === 'loading' && <Skeleton rows={8} />}
      {load.state === 'error' && (
        <div className="flex flex-col gap-3">
          <ErrorState code={load.code} onRetry={load.code === 'NOT_FOUND' ? undefined : () => void fetchAll()} />
          <Link href="/automations" className="text-sm text-primary hover:underline">
            {t('common.back')}
          </Link>
        </div>
      )}
      {load.state === 'pending' && (
        <EmptyState
          title={tr('pending.title')}
          body={tr('pending.body')}
          action={
            <Link
              href={labHref}
              className="rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90"
            >
              {tr('pending.action')}
            </Link>
          }
        />
      )}

      {view && (
        <>
          <ResultsSummary workflow={view.workflow} opportunity={view.opportunity} run={view.run} scriptVersion={view.script.version} />
          {numbers && <DurationCompare numbers={numbers} />}
          <BeforeAfterWorkflow steps={view.workflow.steps} opportunity={view.opportunity} script={view.script} />
          {view.run && numbers && (
            <div className="grid gap-4 laptop:grid-cols-2">
              <ValidationTable run={view.run} />
              <SavingsCompare numbers={numbers} />
            </div>
          )}

          {next.length > 0 && (
            <section aria-labelledby="wmw-next-title" className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-4">
              <h2 id="wmw-next-title" className="flex items-center gap-2 font-semibold">
                <Lightbulb aria-hidden className="size-5 text-accent-foreground" /> {tr('next.title')}
              </h2>
              <ul className="list-inside list-disc text-sm">
                {next.map((r, i) => (
                  <li key={`${r.key}-${i}`} dir="auto">
                    {r.key === 'risk' ? r.text : tr(`next.${r.key}`)}
                  </li>
                ))}
              </ul>
            </section>
          )}

          <div className="grid gap-4 laptop:grid-cols-2">
            <ApprovalHistory history={view.history} />
            {view.run && (
              <Downloads
                script={view.script}
                workflowId={workflowId}
                report={() =>
                  resultsReport({
                    workflow: view.workflow,
                    opportunity: view.opportunity,
                    run: view.run!,
                    history: view.history,
                    scriptId: view.script.id,
                    scriptVersion: view.script.version,
                  })
                }
              />
            )}
          </div>

          <Link href="/automations" className="self-start rounded-lg border bg-surface border-border px-4 py-2.5 text-sm font-semibold hover:border-primary">
            {tr('backToWorkspace')}
          </Link>
        </>
      )}
    </div>
  );
}
