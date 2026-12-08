'use client';
/**
 * OpportunitiesView — P16 /automations/[id]/opportunities: how much repeated work there is and
 * what to automate. Numbers come only from the fixed formula (computeSavings); the agent's
 * advice gives title, feasibility, technology, inputs, outputs and risks. The calculator is
 * editable; changed daily volume / working days are saved on the workflow before the script is
 * generated. Not-feasible opportunities offer a recheck instead. WBS 4.5.1. Owner: Member 4.
 */
import { Ban, Code2 } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useMemo, useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { AutomationOpportunity, Workflow } from '@/contracts/watch-me-work';
import { computeSavings } from '../../services/savings';
import { getWmwService } from '../../services/wmw.service';
import { EmptyState, ErrorState, OriginBadge, Skeleton, useErrorText } from '../states';
import { OpportunityCard } from './OpportunityCard';
import { RiskList } from './RiskList';
import { SavingsCalculator, parseCalc, type CalcDraft } from './SavingsCalculator';
import { SavingsChart } from './SavingsChart';
import { TechList } from './TechList';

type Load =
  | { state: 'loading' }
  | { state: 'error'; code: ErrorCode }
  | { state: 'empty'; workflow: Workflow | null }
  | { state: 'ready'; workflow: Workflow; opportunities: AutomationOpportunity[]; origin: string };

const btnPrimary =
  'flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50';
const btnSecondary =
  'rounded-lg border border-border px-4 py-2.5 text-sm font-semibold hover:border-primary disabled:cursor-not-allowed disabled:opacity-50';

const draftOf = (o: AutomationOpportunity): CalcDraft => ({
  seconds: String(o.secondsPerTransaction),
  perDay: String(o.transactionsPerDay),
  days: String(o.workingDaysPerWeek),
  reductionPct: String(o.reductionPct),
});

export function OpportunitiesView({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw');
  const to = useTranslations('wmw.opportunities');
  const router = useRouter();
  const [load, setLoad] = useState<Load>({ state: 'loading' });
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [draft, setDraft] = useState<CalcDraft | null>(null);
  const [busy, setBusy] = useState<null | 'generate' | 'recheck'>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchAll = useCallback(async () => {
    setLoad({ state: 'loading' });
    setError(null);
    const svc = await getWmwService();
    const w = await svc.getWorkflow(workflowId);
    if (!w.ok) return setLoad({ state: 'error', code: w.error.code });
    const o = await svc.getOpportunities(workflowId);
    if (!o.ok) {
      return o.error.code === 'INSUFFICIENT_DATA'
        ? setLoad({ state: 'empty', workflow: w.data })
        : setLoad({ state: 'error', code: o.error.code });
    }
    if (!o.data.length) return setLoad({ state: 'empty', workflow: w.data });
    setLoad({ state: 'ready', workflow: w.data, opportunities: o.data, origin: o.origin });
    const first = o.data.find((x) => x.feasibility !== 'not_feasible') ?? o.data[0]!;
    setSelectedId(first.id);
    setDraft(draftOf(first));
  }, [workflowId]);

  useEffect(() => {
    void fetchAll();
  }, [fetchAll]);

  const view = load.state === 'ready' ? load : null;
  const selected = view?.opportunities.find((o) => o.id === selectedId) ?? null;
  const parsed = useMemo(() => (draft ? parseCalc(draft) : null), [draft]);
  const values = parsed?.values ?? null;
  const estimate = useMemo(
    () => (values ? computeSavings(values.seconds, values.perDay, values.days, values.reductionPct) : null),
    [values],
  );
  const changed = !!(selected && draft && JSON.stringify(draft) !== JSON.stringify(draftOf(selected)));
  const frequencyChanged =
    !!(view && values) && (values.perDay !== view.workflow.frequency.perDay || values.days !== view.workflow.frequency.workingDaysPerWeek);
  const notFeasible = selected?.feasibility === 'not_feasible';

  const errorText = useErrorText();
  const fail = (code: ErrorCode, message?: string) => setError(errorText(code, message));

  const saveFrequency = async (): Promise<boolean> => {
    if (!frequencyChanged || !values) return true;
    const svc = await getWmwService();
    const res = await svc.updateWorkflow(workflowId, { frequency: { perDay: values.perDay, workingDaysPerWeek: values.days } });
    if (!res.ok) fail(res.error.code, res.error.message);
    return res.ok;
  };

  const onGenerate = async () => {
    setBusy('generate');
    setError(null);
    if (await saveFrequency()) {
      const svc = await getWmwService();
      const res = await svc.generateScript(workflowId);
      if (res.ok) {
        router.push(`/automations/${encodeURIComponent(workflowId)}/test?script=${encodeURIComponent(res.data.id)}`);
        return;
      }
      fail(res.error.code, res.error.message);
    }
    setBusy(null);
  };

  const onRecheck = async () => {
    setBusy('recheck');
    setError(null);
    const ok = await saveFrequency();
    setBusy(null);
    if (ok) await fetchAll();
  };

  const analysisHref = `/automations/${encodeURIComponent(workflowId)}/analysis`;

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label={t('input.breadcrumb')} className="text-sm text-muted">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        {view ? (
          <Link href={analysisHref} dir="auto" className="hover:underline">
            {view.workflow.name}
          </Link>
        ) : (
          <span>{workflowId}</span>
        )}
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span>{t('routes.opportunities')}</span>
      </nav>

      <header className="flex flex-col gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {to('heading')} {view && <OriginBadge origin={view.origin} />}
        </h1>
        <p className="max-w-prose text-sm text-muted">{to('intro')}</p>
      </header>

      {load.state === 'loading' && <Skeleton rows={6} />}
      {load.state === 'error' && (
        <div className="flex flex-col gap-3">
          <ErrorState code={load.code} onRetry={load.code === 'NOT_FOUND' ? undefined : () => void fetchAll()} />
          <Link href="/automations" className="text-sm text-primary hover:underline">
            {t('common.back')}
          </Link>
        </div>
      )}
      {load.state === 'empty' && (
        <EmptyState
          title={to('empty.title')}
          body={to('empty.body')}
          action={
            <Link href={analysisHref} className={btnPrimary}>
              {to('empty.action')}
            </Link>
          }
        />
      )}

      {view && selected && draft && (
        <>
          {view.opportunities.length > 1 ? (
            <div role="group" aria-label={to('choose')} className="grid gap-3 tablet:grid-cols-2">
              {view.opportunities.map((o) => (
                <OpportunityCard
                  key={o.id}
                  opportunity={o}
                  selected={o.id === selected.id}
                  onSelect={(id) => {
                    const next = view.opportunities.find((x) => x.id === id);
                    if (!next) return;
                    setSelectedId(id);
                    setDraft(draftOf(next));
                  }}
                />
              ))}
            </div>
          ) : (
            <OpportunityCard opportunity={selected} selected onSelect={() => {}} />
          )}

          {notFeasible && (
            <section role="status" className="flex flex-col gap-2 rounded-lg border border-error bg-error/10 p-4">
              <h2 className="flex items-center gap-2 font-semibold">
                <Ban aria-hidden className="size-5 text-error" /> {to('notFeasible.title')}
              </h2>
              <p className="text-sm">{to('notFeasible.body')}</p>
            </section>
          )}

          <SavingsCalculator
            draft={draft}
            errors={parsed?.errors ?? {}}
            changed={changed}
            onChange={setDraft}
            onReset={() => setDraft(draftOf(selected))}
          />
          {estimate && values && <SavingsChart estimate={estimate} reductionPct={values.reductionPct} />}

          <div className="grid gap-4 laptop:grid-cols-2">
            <TechList opportunity={selected} />
            <RiskList risks={selected.risks} />
          </div>

          <footer className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
            {frequencyChanged && <p className="text-sm text-muted">{to('frequencyWillSave')}</p>}
            {error && (
              <p role="alert" className="text-sm text-error">
                {error}
              </p>
            )}
            <div className="flex flex-wrap gap-3">
              <Link href={analysisHref} className={btnSecondary}>
                {to('editSteps')}
              </Link>
              {notFeasible ? (
                <button type="button" className={btnPrimary} disabled={!frequencyChanged || !values || busy !== null} onClick={() => void onRecheck()}>
                  {busy === 'recheck' ? to('rechecking') : to('recheck')}
                </button>
              ) : (
                <button type="button" className={btnPrimary} disabled={!values || busy !== null} onClick={() => void onGenerate()}>
                  <Code2 aria-hidden className="size-4" />
                  {busy === 'generate' ? to('generating') : to('generate')}
                </button>
              )}
            </div>
          </footer>
        </>
      )}
    </div>
  );
}
