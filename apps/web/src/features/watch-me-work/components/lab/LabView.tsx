'use client';
/**
 * LabView — P17 /automations/[id]/test: the generated script, the sample files, a test run in
 * the sandbox (logs, comparison with the expected output), retry, download and the user's
 * decision. Approving needs a passed run on the version shown; it opens the results page.
 * The browser never executes the code. WBS 4.6.2. Owner: Member 4.
 */
import { Check, RefreshCw, X } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useId, useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { AutomationScript, AutomationTestResult, Workflow } from '@/contracts/watch-me-work';
import { getWmwService, type ApprovalRecord, type LabSamples, type LabStale } from '../../services/wmw.service';
import { fieldCls } from '../input/TextDescriptionInput';
import { EmptyState, ErrorState, OriginBadge, Skeleton, useErrorText } from '../states';
import { CodeViewer } from './CodeViewer';
import { DesktopScriptPanel } from './DesktopScriptPanel';
import { ComparisonTable } from './ComparisonTable';
import { InputFilePicker } from './InputFilePicker';
import { LibraryList } from './LibraryList';
import { LogConsole } from './LogConsole';
import { RunButton } from './RunButton';
import { SandboxBanner } from './SandboxBanner';

type Load =
  | { state: 'loading' }
  | { state: 'error'; code: ErrorCode }
  | { state: 'noScript'; workflow: Workflow }
  | {
      state: 'ready';
      workflow: Workflow;
      script: AutomationScript;
      samples: LabSamples;
      history: ApprovalRecord[];
      origin: string;
      stale: LabStale | null;
    };

const btnPrimary =
  'flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50';
const btnSecondary =
  'flex items-center gap-2 rounded-lg border border-border px-4 py-2.5 text-sm font-semibold hover:border-error disabled:cursor-not-allowed disabled:opacity-50';

export function LabView({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw');
  const tl = useTranslations('wmw.lab');
  const router = useRouter();
  const noteId = useId();
  const [load, setLoad] = useState<Load>({ state: 'loading' });
  const [run, setRun] = useState<AutomationTestResult | null>(null);
  const [busy, setBusy] = useState<null | 'run' | 'generate' | 'approved' | 'rejected'>(null);
  const [note, setNote] = useState('');
  const [error, setError] = useState<string | null>(null);

  const errorText = useErrorText();
  const fail = (code: ErrorCode, message?: string) => setError(errorText(code, message));

  const fetchAll = useCallback(async () => {
    setLoad({ state: 'loading' });
    setError(null);
    const svc = await getWmwService();
    const [w, lab] = await Promise.all([svc.getWorkflow(workflowId), svc.getLab(workflowId)]);
    if (!w.ok) return setLoad({ state: 'error', code: w.error.code });
    if (!lab.ok) return setLoad({ state: 'error', code: lab.error.code });
    if (!lab.data.script) return setLoad({ state: 'noScript', workflow: w.data });
    setRun(lab.data.lastRun ?? null);
    setLoad({
      state: 'ready',
      workflow: w.data,
      script: lab.data.script,
      samples: lab.data.samples,
      history: lab.data.history,
      origin: lab.origin,
      stale: lab.data.stale ?? null,
    });
  }, [workflowId]);

  useEffect(() => {
    void fetchAll();
  }, [fetchAll]);

  const onGenerate = async () => {
    setBusy('generate');
    setError(null);
    const svc = await getWmwService();
    const res = await svc.generateScript(workflowId);
    setBusy(null);
    if (!res.ok) return fail(res.error.code, res.error.message);
    await fetchAll();
  };

  const view = load.state === 'ready' ? load : null;

  const onRun = async () => {
    if (!view) return;
    setBusy('run');
    setError(null);
    const svc = await getWmwService();
    const res = await svc.testScript(view.script.id);
    if (!res.ok) {
      setBusy(null);
      return fail(res.error.code, res.error.message);
    }
    // A failed v1 is repaired once on the server: show the version that actually ran last.
    if (res.data.scriptId !== view.script.id) {
      const next = await svc.getScript(res.data.scriptId);
      if (next.ok) setLoad({ ...view, script: next.data });
    }
    setRun(res.data);
    setBusy(null);
  };

  const onDecide = async (decision: ApprovalRecord['decision']) => {
    if (!view) return;
    setBusy(decision);
    setError(null);
    const svc = await getWmwService();
    const res = await svc.decideScript(view.script.id, decision, note);
    if (!res.ok) {
      setBusy(null);
      return fail(res.error.code, res.error.message);
    }
    if (decision === 'approved') {
      router.push(`/automations/${encodeURIComponent(workflowId)}/results`);
      return;
    }
    setBusy(null);
    setLoad({ ...view, history: [...view.history, res.data] });
  };

  const inputHref = `/automations/${encodeURIComponent(workflowId)}/input`;
  const oppHref = `/automations/${encodeURIComponent(workflowId)}/opportunities`;
  const runForScript = view && run && run.scriptId === view.script.id ? run : null;
  const decision = view?.history.filter((h) => h.scriptId === view.script.id).at(-1) ?? null;
  const stale = view?.stale ?? null;
  const canApprove = runForScript?.status === 'passed' && !decision && !stale;
  const simulated = run?.simulated ?? view?.origin === 'simulated';

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label={t('input.breadcrumb')} className="text-sm text-muted">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        {load.state === 'ready' || load.state === 'noScript' ? (
          <Link href={oppHref} dir="auto" className="hover:underline">
            {load.workflow.name}
          </Link>
        ) : (
          <span>{workflowId}</span>
        )}
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span>{t('routes.test')}</span>
      </nav>

      <header className="flex flex-col gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {tl('heading')} {view && <OriginBadge origin={view.origin} />}
        </h1>
        <p className="max-w-prose text-sm text-muted">{tl('intro')}</p>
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
      {load.state === 'noScript' && (
        <EmptyState
          title={tl('noScript.title')}
          body={load.workflow.steps.length ? tl('noScript.body') : tl('noScript.noSteps')}
          action={
            load.workflow.steps.length ? (
              <button type="button" className={btnPrimary} disabled={busy !== null} onClick={() => void onGenerate()}>
                {busy === 'generate' ? tl('noScript.generating') : tl('noScript.generate')}
              </button>
            ) : (
              <Link href={`/automations/${encodeURIComponent(workflowId)}/analysis`} className={btnPrimary}>
                {tl('noScript.toAnalysis')}
              </Link>
            )
          }
        />
      )}
      {error && load.state !== 'ready' && (
        <p role="alert" className="text-sm text-error">
          {error}
        </p>
      )}

      {view && (
        <>
          <SandboxBanner simulated={simulated} />
          {stale && (
            <div role="status" className="flex flex-col gap-3 rounded-lg border border-warning bg-warning/10 px-4 py-3 text-sm">
              <p>
                <span className="font-semibold">{tl(`stale.${stale}.title`)}</span> {tl(`stale.${stale}.body`)}
              </p>
              {stale === 'inputs_changed' ? (
                <Link href={`/automations/${encodeURIComponent(workflowId)}/analysis`} className={`${btnPrimary} self-start`}>
                  {tl('stale.toAnalysis')}
                </Link>
              ) : (
                <button type="button" className={`${btnPrimary} self-start`} disabled={busy !== null} onClick={() => void onGenerate()}>
                  <RefreshCw aria-hidden className="size-4" />
                  {busy === 'generate' ? tl('noScript.generating') : tl('stale.regenerate')}
                </button>
              )}
            </div>
          )}

          <div className="grid gap-4 laptop:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
            <CodeViewer script={view.script} />
            <aside className="flex flex-col gap-4 rounded-lg border bg-surface border-border p-4">
              <LibraryList libraries={view.script.libraries} />
              <InputFilePicker samples={view.samples} inputHref={inputHref} />
              <RunButton
                running={busy === 'run'}
                retry={runForScript?.status === 'failed'}
                disabled={busy !== null || view.samples.source === 'none' || !!decision || !!stale}
                onRun={() => void onRun()}
              />
            </aside>
          </div>

          <div className="grid gap-4 laptop:grid-cols-2">
            <LogConsole logs={runForScript?.logs ?? []} running={busy === 'run'} />
            {runForScript ? (
              <ComparisonTable run={runForScript} />
            ) : (
              <p className="self-center text-sm text-muted">{tl('notRunYet')}</p>
            )}
          </div>

          <footer className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
            {decision ? (
              <p role="status" className={`text-sm font-semibold ${decision.decision === 'approved' ? 'text-success' : 'text-error'}`}>
                {decision.decision === 'approved' ? tl('decision.approvedAlready') : tl('decision.rejectedAlready')}
                {decision.decision === 'approved' && (
                  <Link href={`/automations/${encodeURIComponent(workflowId)}/results`} className="ms-2 text-primary hover:underline">
                    {tl('decision.toResults')}
                  </Link>
                )}
              </p>
            ) : (
              <>
                <p className="text-sm text-muted">
                  {stale ? tl('stale.decision') : canApprove ? tl('decision.ready') : tl('decision.needsPass')}
                </p>
                <label htmlFor={noteId} className="flex flex-col gap-1 text-sm font-semibold">
                  {tl('decision.note')}
                  <textarea
                    id={noteId}
                    dir="auto"
                    rows={2}
                    maxLength={1000}
                    value={note}
                    onChange={(e) => setNote(e.target.value)}
                    className={fieldCls}
                  />
                </label>
              </>
            )}
            {error && (
              <p role="alert" className="text-sm text-error">
                {error}
              </p>
            )}
            {!decision && !stale && (
              <div className="flex flex-wrap gap-3">
                <button type="button" className={btnPrimary} disabled={!canApprove || busy !== null} onClick={() => void onDecide('approved')}>
                  <Check aria-hidden className="size-4" />
                  {busy === 'approved' ? tl('decision.saving') : tl('decision.approve')}
                </button>
                <button type="button" className={btnSecondary} disabled={busy !== null} onClick={() => void onDecide('rejected')}>
                  <X aria-hidden className="size-4" />
                  {busy === 'rejected' ? tl('decision.saving') : tl('decision.reject')}
                </button>
              </div>
            )}
          </footer>
        </>
      )}

      {(view || (load.state === 'noScript' && load.workflow.steps.length > 0)) && (
        <DesktopScriptPanel workflowId={workflowId} />
      )}
    </div>
  );
}
