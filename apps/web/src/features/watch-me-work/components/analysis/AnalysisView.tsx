'use client';
/**
 * AnalysisView — P15 /automations/[id]/analysis: the extracted workflow with its evidence.
 * Loads the workflow, its inputs and the latest analysis (runs the analysis when inputs are
 * ready but nothing was analysed yet). The user edits steps, confirms inferred steps and
 * conflicts, answers clarification questions, saves, then continues to opportunities.
 * WBS 4.4.3. Owner: Member 4.
 */
import { FileText, Image as ImageIcon, Video } from 'lucide-react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { Workflow, WorkflowInput, WorkflowStep } from '@/contracts/watch-me-work';
import { incomplete, sameSteps, totalSeconds, unconfirmed } from '../../services/stepsEdit';
import { recordingFor } from '../../services/recordingCache';
import { getWmwService, type AnalysisResult, type Keyframe, type WmwService } from '../../services/wmw.service';
import { EmptyState, ErrorState, OriginBadge, Skeleton, useErrorText } from '../states';
import { AnalysisProgress } from './AnalysisProgress';
import { ClarificationQuestions } from './ClarificationQuestions';
import { ConflictWarning } from './ConflictWarning';
import { EvidencePanel } from './EvidencePanel';
import { KeyframeStrip } from './KeyframeStrip';
import { ScreenshotSequence } from './ScreenshotSequence';
import { VideoPlayer, type Seek } from './VideoPlayer';
import { VideoTimeline } from './VideoTimeline';
import { WorkflowEditor } from './WorkflowEditor';

/** Waiting for an analysis already running: poll every 1.5 s for up to 5 minutes. */
export const WAIT_POLL_MS = 1500;
const WAIT_POLLS = 200;

type Load =
  | { state: 'loading' }
  | { state: 'analyzing'; since: number }
  | { state: 'error'; code: ErrorCode }
  | { state: 'empty'; workflow: Workflow }
  | { state: 'ready'; workflow: Workflow; input: WorkflowInput | null; analysis: AnalysisResult; origin: string };

const SOURCES = ['text', 'screenshots', 'video'] as const;
const btnPrimary =
  'rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50';
const btnSecondary = 'rounded-lg border border-border px-4 py-2.5 text-sm font-semibold hover:border-primary disabled:cursor-not-allowed disabled:opacity-50';

/** Answers go into the description so the next run sees them (text when present, else overall). */
function withAnswers(input: WorkflowInput, answers: { question: string; answer: string }[]): WorkflowInput {
  const block = answers.map((a) => `${a.question}\n${a.answer.trim()}`).join('\n\n');
  if (input.text) return { ...input, text: { ...input.text, description: `${input.text.description}\n\n${block}` } };
  return { ...input, overallDescription: [input.overallDescription, block].filter(Boolean).join('\n\n') };
}

/** Where a step starts in the recording, from its video evidence. */
function videoStart(step: WorkflowStep | null | undefined): number | null {
  return step?.evidence.find((e) => e.source === 'video' && e.startSec != null)?.startSec ?? null;
}

export function AnalysisView({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw');
  const ta = useTranslations('wmw.analysis');
  const errorText = useErrorText();
  const router = useRouter();
  const [load, setLoad] = useState<Load>({ state: 'loading' });
  const [steps, setSteps] = useState<WorkflowStep[]>([]);
  const [saved, setSaved] = useState<WorkflowStep[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [conflictOk, setConflictOk] = useState(false);
  const [busy, setBusy] = useState<null | 'save' | 'continue' | 'answer'>(null);
  const [notice, setNotice] = useState<{ kind: 'ok' | 'error'; text: string } | null>(null);
  const [service, setService] = useState<WmwService | null>(null);
  const [keyframes, setKeyframes] = useState<Keyframe[]>([]);
  const [seek, setSeek] = useState<Seek | null>(null);

  const ready = useCallback((workflow: Workflow, input: WorkflowInput | null, analysis: AnalysisResult, origin: string) => {
    setLoad({ state: 'ready', workflow, input, analysis, origin });
    setSteps(analysis.steps);
    setSaved(analysis.steps);
    setSelectedId(analysis.steps[0]?.id ?? null);
    setConflictOk(false);
  }, []);

  // Each load gets a number; a newer load (or leaving the page) stops an older one's polling.
  const loadNo = useRef(0);
  useEffect(() => () => void (loadNo.current += 1), []);

  const fetchAll = useCallback(async () => {
    const mine = ++loadNo.current;
    setLoad({ state: 'loading' });
    setNotice(null);
    const svc = await getWmwService();
    setService(svc);
    const loadAll = () => Promise.all([svc.getWorkflow(workflowId), svc.getInputs(workflowId), svc.getAnalysis(workflowId)]);
    let [w, inp, a] = await loadAll();
    if (w.ok && w.data.status === 'analyzing') {
      // Another analysis is running (e.g. the page was refreshed during it): wait for it rather
      // than show the old steps or start a second one.
      setLoad({ state: 'analyzing', since: Date.now() });
      for (let i = 0; i < WAIT_POLLS && w.ok && w.data.status === 'analyzing'; i++) {
        await new Promise((r) => setTimeout(r, WAIT_POLL_MS));
        if (mine !== loadNo.current) return;
        w = await svc.getWorkflow(workflowId);
      }
      if (w.ok && w.data.status === 'analyzing') return setLoad({ state: 'error', code: 'UNKNOWN' });
      [w, inp, a] = await loadAll();
    }
    if (mine !== loadNo.current) return;
    if (!w.ok) return setLoad({ state: 'error', code: w.error.code });
    const input = inp.ok ? inp.data : null;
    // input_ready = the inputs were saved after the stored analysis (or there is none yet): run
    // it again rather than show steps from the old inputs.
    const outdated = w.data.status === 'input_ready' && !!input;
    if (a.ok && !outdated) return ready(w.data, input, a.data, a.origin);
    if (!a.ok && a.error.code !== 'NOT_FOUND') return setLoad({ state: 'error', code: a.error.code });
    if (!input) return setLoad({ state: 'empty', workflow: w.data });
    setLoad({ state: 'analyzing', since: Date.now() });
    const run = await svc.analyze(workflowId);
    if (!run.ok) {
      return run.error.code === 'INSUFFICIENT_DATA'
        ? setLoad({ state: 'empty', workflow: w.data })
        : setLoad({ state: 'error', code: run.error.code });
    }
    ready(w.data, input, run.data, run.origin);
  }, [workflowId, ready]);

  useEffect(() => {
    void fetchAll();
  }, [fetchAll]);

  const svcError = (code: ErrorCode, message?: string) =>
    setNotice({ kind: 'error', text: errorText(code, message) });

  const save = async (): Promise<boolean> => {
    if (sameSteps(steps, saved)) return true;
    const svc = await getWmwService();
    const res = await svc.updateWorkflow(workflowId, { steps });
    if (!res.ok) {
      svcError(res.error.code, res.error.message);
      return false;
    }
    setSaved(steps);
    return true;
  };

  const onSave = async () => {
    setBusy('save');
    setNotice(null);
    if (await save()) setNotice({ kind: 'ok', text: ta('saved') });
    setBusy(null);
  };

  const onContinue = async () => {
    setBusy('continue');
    setNotice(null);
    if (await save()) {
      router.push(`/automations/${encodeURIComponent(workflowId)}/opportunities`);
      return;
    }
    setBusy(null);
  };

  const onAnswers = async (answers: { question: string; answer: string }[]) => {
    if (load.state !== 'ready' || !load.input) return;
    setBusy('answer');
    setNotice(null);
    const svc = await getWmwService();
    const put = await svc.saveInputs(withAnswers(load.input, answers));
    if (!put.ok) {
      svcError(put.error.code, put.error.message);
      return setBusy(null);
    }
    const run = await svc.analyze(workflowId);
    setBusy(null);
    if (!run.ok) return svcError(run.error.code, run.error.message);
    ready(load.workflow, put.data, run.data, run.origin);
  };

  const view = load.state === 'ready' ? load : null;
  const shownAnalysis = view?.analysis ?? null;

  // Key moments of the recording, once per analysis shown (WBS 4.4.3).
  useEffect(() => {
    if (!shownAnalysis) return;
    let live = true;
    void (async () => {
      const svc = await getWmwService();
      const res = await svc.getKeyframes(workflowId);
      if (live) setKeyframes(res.ok ? res.data : []);
    })();
    return () => {
      live = false;
    };
  }, [shownAnalysis, workflowId]);

  const recording = useMemo(() => (shownAnalysis ? recordingFor(workflowId) : null), [shownAnalysis, workflowId]);
  const seekTo = (sec: number) => setSeek((prev) => ({ sec, n: (prev?.n ?? 0) + 1 }));

  /** Select a step and move the recording to where it happens. */
  const selectStep = (id: string) => {
    setSelectedId(id);
    const sec = videoStart(steps.find((s) => s.id === id));
    if (sec != null) seekTo(sec);
  };

  /** A key moment: move the recording there and select the step it belongs to. */
  const onKeyframe = (k: Keyframe) => {
    seekTo(k.startSec);
    const timed = steps.filter((s) => videoStart(s) != null);
    const inside = timed.find((s) => videoStart(s)! >= k.startSec - 0.01 && videoStart(s)! < k.endSec + 0.01);
    const before = timed.filter((s) => videoStart(s)! <= k.startSec + 0.01).sort((a, b) => videoStart(b)! - videoStart(a)!)[0];
    const match = inside ?? before;
    if (match) setSelectedId(match.id);
  };
  const blockers = useMemo(() => {
    if (!view) return [];
    const out: string[] = [];
    if (!steps.length) out.push(ta('blockers.noSteps'));
    const inferred = unconfirmed(steps).length;
    if (inferred) out.push(ta('blockers.inferred', { count: inferred }));
    const empty = incomplete(steps).length;
    if (empty) out.push(ta('blockers.incomplete', { count: empty }));
    if (view.analysis.conflicts.length && !conflictOk) out.push(ta('blockers.conflict'));
    return out;
  }, [view, steps, conflictOk, ta]);

  const inputHref = `/automations/${encodeURIComponent(workflowId)}/input`;
  const selected = steps.find((s) => s.id === selectedId) ?? null;
  const dirty = !sameSteps(steps, saved);
  const repeatCounts = Object.fromEntries((view?.analysis.repetitions ?? []).map((r) => [r.id, r.repeatCount]));
  const usedSources = view ? SOURCES.filter((s) => view.input?.modes.includes(s) || steps.some((st) => st.evidence.some((e) => e.source === s))) : [];

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label={t('input.breadcrumb')} className="text-sm text-muted">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        {load.state === 'ready' || load.state === 'empty' ? (
          <Link href={inputHref} dir="auto" className="hover:underline">
            {load.workflow.name}
          </Link>
        ) : (
          <span>{workflowId}</span>
        )}
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span>{t('routes.analysis')}</span>
      </nav>

      <header className="flex flex-col gap-1">
        <h1 className="flex flex-wrap items-center gap-2 text-2xl font-bold">
          {ta('heading')} {view && <OriginBadge origin={view.origin} />}
        </h1>
        {view && (
          <div className="flex flex-wrap items-center gap-2 text-sm text-muted">
            <span dir="auto" className="font-semibold text-text">
              {view.workflow.name}
            </span>
            <span aria-hidden>·</span>
            <span data-testid="combination">{ta(`combination.${view.analysis.combination}`)}</span>
            {usedSources.map((s) => (
              <span key={s} className="flex items-center gap-1 rounded-full border border-border px-2 py-0.5 text-xs">
                {s === 'text' && <FileText aria-hidden className="size-3.5" />}
                {s === 'screenshots' && <ImageIcon aria-hidden className="size-3.5" />}
                {s === 'video' && <Video aria-hidden className="size-3.5" />}
                {ta(`evidence.source.${s}`)}
              </span>
            ))}
          </div>
        )}
        <p className="max-w-prose text-sm text-muted">{ta('intro')}</p>
      </header>

      {load.state === 'loading' && <Skeleton rows={6} />}
      {load.state === 'analyzing' && (
        <div role="status" className="flex flex-col gap-3">
          <p className="text-sm font-semibold">{ta('analyzing')}</p>
          <AnalysisProgress workflowId={workflowId} since={load.since} />
          <Skeleton rows={6} />
        </div>
      )}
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
          title={ta('empty.title')}
          body={ta('empty.body')}
          action={
            <Link href={inputHref} className={btnPrimary}>
              {ta('empty.action')}
            </Link>
          }
        />
      )}

      {view && (
        <>
          <ConflictWarning conflicts={view.analysis.conflicts} confirmed={conflictOk} onConfirm={setConflictOk} />
          <ClarificationQuestions
            key={view.analysis.clarificationQuestions.join('|')}
            questions={view.input ? view.analysis.clarificationQuestions : []}
            blocking={view.analysis.status === 'needs_info'}
            submitting={busy === 'answer'}
            inputHref={inputHref}
            onSubmit={(a) => void onAnswers(a)}
          />
          {view.analysis.status === 'needs_info' && !view.input && (
            <EmptyState
              title={ta('questions.blockingTitle')}
              body={ta('questions.blockingBody')}
              action={
                <Link href={inputHref} className={btnPrimary}>
                  {ta('questions.editInputs')}
                </Link>
              }
            />
          )}

          {(steps.length > 0 || view.analysis.status === 'analyzed') && (
            <>
              <VideoTimeline
                steps={steps}
                repetition={view.analysis.repetitions[0]}
                recordingSec={view.input?.video?.durationSec}
                selectedId={selectedId}
                onSelect={selectStep}
              />
              {view.input?.modes.includes('video') && (
                <section aria-labelledby="wmw-recording" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
                  <h2 id="wmw-recording" className="text-base font-semibold">
                    {ta('recording.title')}
                  </h2>
                  <div className="laptop:max-w-3xl">
                    <VideoPlayer file={recording} seek={seek} />
                  </div>
                  <KeyframeStrip
                    keyframes={keyframes}
                    urlFor={(i) => service?.keyframeUrl(workflowId, i) ?? null}
                    activeSec={videoStart(selected)}
                    onSelect={onKeyframe}
                  />
                </section>
              )}
              {view.input?.modes.includes('screenshots') && !!view.input.screenshots?.length && (
                <ScreenshotSequence
                  screenshots={view.input.screenshots}
                  steps={steps}
                  urlFor={(sid) => service?.screenshotUrl(workflowId, sid) ?? null}
                  selectedId={selectedId}
                  onSelect={selectStep}
                />
              )}
              <div className="grid gap-4 laptop:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
                <WorkflowEditor steps={steps} repeatCounts={repeatCounts} selectedId={selectedId} onSelect={selectStep} onChange={setSteps} />
                <div className="laptop:sticky laptop:top-4 laptop:self-start">
                  <EvidencePanel
                    step={selected}
                    input={view.input}
                    screenshotUrl={(sid) => service?.screenshotUrl(workflowId, sid) ?? null}
                  />
                </div>
              </div>

              <footer className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
                <p className="text-sm text-muted">
                  {ta('summary', { count: steps.length, sec: totalSeconds(steps) })}
                  {dirty && <span className="ms-2 font-semibold text-warning">{ta('unsaved')}</span>}
                </p>
                {blockers.length > 0 && (
                  <ul aria-label={ta('blockers.title')} className="list-inside list-disc text-sm text-warning">
                    {blockers.map((b) => (
                      <li key={b}>{b}</li>
                    ))}
                  </ul>
                )}
                {notice && (
                  <p role={notice.kind === 'error' ? 'alert' : 'status'} className={`text-sm ${notice.kind === 'error' ? 'text-error' : 'text-success'}`}>
                    {notice.text}
                  </p>
                )}
                <div className="flex flex-wrap gap-3">
                  <button type="button" className={btnSecondary} disabled={!dirty || busy !== null || incomplete(steps).length > 0} onClick={() => void onSave()}>
                    {busy === 'save' ? ta('saving') : ta('save')}
                  </button>
                  <button type="button" className={btnPrimary} disabled={blockers.length > 0 || busy !== null} onClick={() => void onContinue()}>
                    {busy === 'continue' ? ta('saving') : ta('continue')}
                  </button>
                </div>
              </footer>
            </>
          )}
        </>
      )}
    </div>
  );
}
