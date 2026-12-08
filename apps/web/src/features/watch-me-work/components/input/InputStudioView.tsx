'use client';
/**
 * InputStudioView — P14 /automations/[id]/input: loads the workflow and any saved inputs,
 * renders the studio, uploads on Analyze and moves on to the analysis page.
 * WBS 4.3.1. Owner: Member 4.
 */
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { Workflow } from '@/contracts/watch-me-work';
import { EMPTY_DRAFT, fromWorkflowInput, type InputDraft } from '../../services/inputDraft';
import { getWmwService } from '../../services/wmw.service';
import { ErrorState, OriginBadge, Skeleton, useErrorText } from '../states';
import { InputStudio } from './InputStudio';
import { rememberRecording } from '../../services/recordingCache';

type Load =
  | { state: 'loading' }
  | { state: 'error'; code: ErrorCode }
  | { state: 'ready'; workflow: Workflow; draft: InputDraft; origin: string };

export function InputStudioView({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw');
  const errorText = useErrorText();
  const router = useRouter();
  const [load, setLoad] = useState<Load>({ state: 'loading' });
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const fetchAll = useCallback(async () => {
    setLoad({ state: 'loading' });
    const svc = await getWmwService();
    const [w, inp] = await Promise.all([svc.getWorkflow(workflowId), svc.getInputs(workflowId)]);
    if (!w.ok) return setLoad({ state: 'error', code: w.error.code });
    const draft = inp.ok
      ? fromWorkflowInput(inp.data, { perDay: w.data.frequency.perDay })
      : { ...EMPTY_DRAFT, frequencyPerDay: String(w.data.frequency.perDay) };
    setLoad({ state: 'ready', workflow: w.data, draft, origin: w.origin });
  }, [workflowId]);

  useEffect(() => {
    void fetchAll();
  }, [fetchAll]);

  const onSubmit = async (draft: InputDraft) => {
    setSubmitting(true);
    setSubmitError(null);
    const svc = await getWmwService();
    const res = await svc.uploadInputs(workflowId, draft);
    if (res.ok) {
      // The analysis page plays it from memory; the server deletes its copy after extraction.
      if (draft.modes.includes('video') && draft.video?.file) rememberRecording(workflowId, draft.video.file);
      router.push(`/automations/${encodeURIComponent(workflowId)}/analysis`);
      return;
    }
    setSubmitError(errorText(res.error.code, res.error.message));
    setSubmitting(false);
  };

  return (
    <div className="flex flex-col gap-5">
      <nav aria-label={t('input.breadcrumb')} className="text-sm text-muted">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span>{load.state === 'ready' ? load.workflow.name : workflowId}</span>
      </nav>

      <header>
        <h1 className="flex items-center gap-2 text-2xl font-bold">
          {t('input.heading')} {load.state === 'ready' && <OriginBadge origin={load.origin} />}
        </h1>
        {load.state === 'ready' && (
          <p className="text-sm text-muted">
            <span dir="auto" className="font-semibold text-text">
              {load.workflow.name}
            </span>{' '}
            · {t(`category.${load.workflow.category}`)} · {t('input.perDay', { count: load.workflow.frequency.perDay })}
          </p>
        )}
        <p className="mt-1 max-w-prose text-sm text-muted">{t('input.intro')}</p>
      </header>

      {load.state === 'loading' && <Skeleton rows={5} />}
      {load.state === 'error' && (
        <div className="flex flex-col gap-3">
          <ErrorState code={load.code} onRetry={load.code === 'NOT_FOUND' ? undefined : () => void fetchAll()} />
          <Link href="/automations" className="text-sm text-primary hover:underline">
            {t('common.back')}
          </Link>
        </div>
      )}
      {load.state === 'ready' && (
        <InputStudio key={load.workflow.id} initial={load.draft} submitting={submitting} submitError={submitError} onSubmit={onSubmit} />
      )}
    </div>
  );
}
