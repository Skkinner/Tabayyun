'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useState } from 'react';
import { errorKey } from '../../hooks/errors';
import { useInterview } from '../../hooks/useInterview';
import { useProject } from '../../hooks/useProject';
import { ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { ChatPanel } from './ChatPanel';
import { InterviewProgress } from './InterviewProgress';
import { LiveProblemPanel } from './LiveProblemPanel';
import { MissingInfoList } from './MissingInfoList';
import { SuggestedAnswers } from './SuggestedAnswers';

export function InterviewScreen({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const project = useProject(projectId);
  const interview = useInterview(projectId, project.data, project.status !== 'loading');
  const { messages, problem, progress, finished, highlighted, suggestions } = interview.data;
  const [draft, setDraft] = useState('');
  const sending = interview.status === 'sending';
  const hasConversation = messages.length > 0;
  const { clearHighlight } = interview.actions;

  useEffect(() => {
    if (highlighted.length === 0) return;
    const timer = setTimeout(clearHighlight, 2500);
    return () => clearTimeout(timer);
  }, [highlighted, clearHighlight]);

  async function submit() {
    const text = draft.trim();
    if (!text) return;
    setDraft('');
    const ok = await interview.actions.answer(text);
    if (!ok) setDraft(text);
  }

  function pick(text: string) {
    setDraft(text);
    document.getElementById('interview-answer')?.focus();
  }

  const eyebrow = project.data ? `${t('interview.eyebrow')} · ${project.data.name}` : t('interview.eyebrow');

  return (
    <div>
      <PageHeader eyebrow={eyebrow} title={t('interview.title')} description={t('interview.description')} />
      <div className="mb-4">
        <InterviewProgress
          progress={progress}
          finished={finished}
          finishing={interview.pendingAction === 'finish'}
          canFinish={hasConversation && !sending}
          onFinish={() => interview.actions.finish()}
          reviewHref={`/projects/${projectId}/problem`}
        />
      </div>
      {finished ? <p className="mb-4 rounded-md border-s-4 border-primary bg-accent px-3 py-2 text-sm">{t('interview.finishedNote')}</p> : null}
      {interview.status === 'loading' && !hasConversation ? (
        <div className="grid gap-4 lg:grid-cols-5">
          <div className="lg:col-span-3">
            <LoadingBlock lines={5} />
          </div>
          <div className="lg:col-span-2">
            <LoadingBlock lines={8} />
          </div>
        </div>
      ) : interview.status === 'error' && !hasConversation ? (
        <ErrorBlock message={`${t('interview.startError')} ${t(errorKey(interview.error))}`} onRetry={interview.actions.retry} />
      ) : (
        <div className="grid items-start gap-4 lg:grid-cols-5">
          <div className="flex flex-col gap-3 lg:col-span-3">
            <ChatPanel messages={messages} thinking={sending} disabled={sending} draft={draft} onDraftChange={setDraft} onSubmit={submit} />
            <SuggestedAnswers suggestions={suggestions} onPick={pick} disabled={sending} />
            {interview.status === 'error' ? <ErrorBlock message={t(errorKey(interview.error))} onRetry={interview.actions.retry} /> : null}
          </div>
          <div className="flex flex-col gap-3 lg:col-span-2">
            <LiveProblemPanel problem={problem} highlighted={highlighted} />
            <MissingInfoList items={problem?.missingInformation ?? []} />
          </div>
        </div>
      )}
    </div>
  );
}
