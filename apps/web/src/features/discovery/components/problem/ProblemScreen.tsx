'use client';

import Link from 'next/link';
import { useLocale, useTranslations } from 'next-intl';
import { useState } from 'react';
import { errorKey } from '../../hooks/errors';
import { useProblemStatement } from '../../hooks/useProblemStatement';
import { formatDate } from '../../lib/format';
import { missingForApproval } from '../../lib/problem-fields';
import type { ProblemPatch } from '../../types';
import { AiBadge } from '../shared/AiBadge';
import { EmptyBlock, ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { cardClass, chipClass, primaryButtonClass, secondaryButtonClass, warningPanelClass } from '../shared/styles';
import { ProblemApprovalGate } from './ProblemApprovalGate';
import { ProblemStatementEditor } from './ProblemStatementEditor';
import { STATUS_STYLE, VersionBadge } from './VersionBadge';

interface PendingSave {
  patch: ProblemPatch;
  resolve: (ok: boolean) => void;
}

export function ProblemScreen({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const locale = useLocale();
  const statement = useProblemStatement(projectId);
  const { problem, versions } = statement.data;
  const [editing, setEditing] = useState(false);
  const [pendingSave, setPendingSave] = useState<PendingSave | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  if (statement.status === 'loading') return <LoadingBlock lines={8} />;
  if (statement.status === 'empty') {
    return (
      <EmptyBlock
        title={t('problem.emptyTitle')}
        body={t('problem.emptyBody')}
        action={
          <Link href={`/projects/${projectId}/interview`} className={primaryButtonClass}>
            {t('problem.goToInterview')}
          </Link>
        }
      />
    );
  }
  if (statement.status === 'error' || !problem) {
    return <ErrorBlock message={t(errorKey(statement.error))} onRetry={statement.actions.reload} />;
  }

  const nextVersion = problem.version + 1;

  async function doSave(patch: ProblemPatch): Promise<boolean> {
    setNotice(null);
    const saved = await statement.actions.saveField(patch);
    if (saved) setNotice(t('problem.saved', { version: saved.version }));
    return Boolean(saved);
  }

  function requestSave(patch: ProblemPatch): Promise<boolean> {
    if (problem?.status !== 'approved') return doSave(patch);
    return new Promise((resolve) => setPendingSave({ patch, resolve }));
  }

  async function confirmSave() {
    if (!pendingSave) return;
    const current = pendingSave;
    setPendingSave(null);
    current.resolve(await doSave(current.patch));
  }

  function cancelSave() {
    if (!pendingSave) return;
    pendingSave.resolve(false);
    setPendingSave(null);
  }

  async function approve() {
    setNotice(null);
    const approved = await statement.actions.approve();
    if (approved) setNotice(t('problem.approvedToast', { version: approved.version }));
  }

  return (
    <div>
      <PageHeader
        eyebrow={t('problem.eyebrow')}
        title={t('problem.title')}
        description={t('problem.description')}
        actions={
          <>
            <VersionBadge version={problem.version} status={problem.status} />
            <AiBadge origin={problem.origin} />
            <Link href={`/projects/${projectId}/interview`} className={secondaryButtonClass}>
              {t('problem.backToInterview')}
            </Link>
          </>
        }
      />
      {notice ? (
        <p role="status" className="mb-4 rounded-lg bg-[#142B25] px-4 py-2.5 text-sm text-white">
          {notice}
        </p>
      ) : null}
      {statement.error ? (
        <div className="mb-4">
          <ErrorBlock message={t(errorKey(statement.error))} />
        </div>
      ) : null}
      {problem.status === 'needs_review' ? <p className={`${warningPanelClass} mb-4 text-sm`}>{t('problem.needsReviewNote')}</p> : null}
      {pendingSave ? (
        <div role="alertdialog" aria-labelledby="confirm-title" aria-describedby="confirm-body" className={`${warningPanelClass} mb-4`}>
          <h3 id="confirm-title" className="font-semibold">
            {t('problem.confirmTitle', { version: nextVersion })}
          </h3>
          <p id="confirm-body" className="mb-3 mt-1 text-sm">
            {t('problem.confirmBody', { version: nextVersion })}
          </p>
          <div className="flex gap-2">
            <button type="button" className={secondaryButtonClass} onClick={cancelSave} autoFocus>
              {t('common.cancel')}
            </button>
            <button type="button" className={primaryButtonClass} onClick={confirmSave}>
              {t('problem.confirmSave')}
            </button>
          </div>
        </div>
      ) : null}
      <div className="grid items-start gap-4 lg:grid-cols-3">
        <div className="lg:col-span-2">
          <ProblemStatementEditor problem={problem} disabled={statement.busy !== null} onSaveField={requestSave} onEditingChange={setEditing} />
        </div>
        <aside className="flex flex-col gap-4 lg:sticky lg:top-4">
          <ProblemApprovalGate
            problem={problem}
            missingMandatory={missingForApproval(problem)}
            editing={editing}
            approving={statement.busy === 'approving'}
            onApprove={approve}
            dataHref={`/projects/${projectId}/data`}
          />
          <section className={cardClass} aria-labelledby="versions-title">
            <h2 id="versions-title" className="mb-2 text-sm font-semibold">
              {t('problem.versions')}
            </h2>
            <ol className="flex flex-col gap-2 text-sm">
              {[...versions].reverse().map((item) => (
                <li key={item.version} className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-xs text-muted-foreground">v{item.version}</span>
                  <span className={`${chipClass} ${STATUS_STYLE[item.status]}`}>{t(`problem.status.${item.status}`)}</span>
                  <span className="text-xs text-muted-foreground">{formatDate(item.approvedAt ?? item.updatedAt, locale)}</span>
                </li>
              ))}
            </ol>
          </section>
        </aside>
      </div>
    </div>
  );
}
