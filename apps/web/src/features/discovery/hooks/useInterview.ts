'use client';

import { useLocale } from 'next-intl';
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import type { Locale } from '@/contracts/common';
import type { InterviewMessage } from '@/contracts/discovery';
import type { Project } from '@/contracts/project';
import { afterInterviewFinished } from '../lib/project-stages';
import { getDiscoveryService } from '../services/discovery.service';
import { getProjectRepository } from '../services/project-repository';
import { useInterviewStore } from '../store/interview.store';
import type { InterviewAction, ProjectContext } from '../types';
import type { DiscoveryFailure } from './errors';

export type InterviewStatus = 'loading' | 'ready' | 'sending' | 'error';

function contextOf(projectId: string, project: Project | undefined): ProjectContext {
  if (!project) return { id: projectId };
  return {
    id: projectId,
    name: project.name,
    organization: project.organization,
    industry: project.industry,
    initialProblem: project.initialProblem,
    desiredOutcome: project.desiredOutcome,
    notes: project.notes,
    demo: project.demo,
  };
}

export function useInterview(projectId: string, project: Project | undefined, projectReady: boolean) {
  const locale = useLocale() as Locale;
  const service = useMemo(() => getDiscoveryService(), []);
  const messages = useInterviewStore((state) => state.messages);
  const problem = useInterviewStore((state) => state.problem);
  const progress = useInterviewStore((state) => state.progress);
  const finished = useInterviewStore((state) => state.finished);
  const highlighted = useInterviewStore((state) => state.highlighted);
  const [status, setStatus] = useState<InterviewStatus>('loading');
  const [pendingAction, setPendingAction] = useState<InterviewAction | null>(null);
  const [error, setError] = useState<DiscoveryFailure | null>(null);
  const active = useRef(true);
  const started = useRef(false);
  const retryAction = useRef<(() => void) | null>(null);
  const wasFinished = useRef(false);

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  useLayoutEffect(() => {
    useInterviewStore.getState().reset(projectId);
  }, [projectId]);

  const isCurrent = useCallback(() => active.current && useInterviewStore.getState().projectId === projectId, [projectId]);

  const markFinished = useCallback(async () => {
    try {
      const repository = getProjectRepository();
      const current = await repository.get(projectId);
      if (current) await repository.update(projectId, afterInterviewFinished(current));
    } catch {
      return;
    }
  }, [projectId]);

  const send = useCallback(
    async (action: InterviewAction, text = ''): Promise<boolean> => {
      const store = useInterviewStore.getState();
      setStatus('sending');
      setPendingAction(action);
      setError(null);
      let pendingId: string | null = null;
      if (action === 'answer') {
        pendingId = `pending_${Date.now()}`;
        const pending: InterviewMessage = {
          id: pendingId,
          projectId,
          role: 'user',
          kind: 'answer',
          text,
          createdAt: new Date().toISOString(),
          origin: 'user',
        };
        store.addPending(pending);
      }
      const response = await service.sendInterview(projectId, {
        action,
        text,
        locale,
        project: action === 'start' ? contextOf(projectId, project) : undefined,
      });
      if (!isCurrent()) return false;
      if (!response.ok) {
        if (pendingId) useInterviewStore.getState().removePending(pendingId);
        setError(response.error);
        setStatus('error');
        setPendingAction(null);
        retryAction.current = () => {
          send(action, text);
        };
        return false;
      }
      const result = response.data;
      const added = result.userMessage ? [result.userMessage, result.reply] : [result.reply];
      useInterviewStore.getState().applyTurn(pendingId, added, result.problem, result.progress, result.finished);
      setStatus('ready');
      setPendingAction(null);
      if (result.finished && !wasFinished.current) markFinished();
      wasFinished.current = result.finished;
      return true;
    },
    [service, projectId, locale, project, isCurrent, markFinished],
  );

  const load = useCallback(async () => {
    useInterviewStore.getState().reset(projectId);
    setStatus('loading');
    setError(null);
    const response = await service.getInterview(projectId);
    if (!isCurrent()) return;
    if (!response.ok) {
      setError(response.error);
      setStatus('error');
      retryAction.current = () => {
        load();
      };
      return;
    }
    const state = response.data;
    useInterviewStore.getState().load({
      messages: state.messages,
      problem: state.problem ?? null,
      progress: state.progress,
      finished: state.finished,
    });
    wasFinished.current = state.finished;
    if (state.messages.length === 0) {
      await send('start');
    } else {
      setStatus('ready');
    }
  }, [service, projectId, send, isCurrent]);

  useEffect(() => {
    if (!projectReady || started.current) return;
    started.current = true;
    load();
  }, [projectReady, load]);

  const retry = useCallback(() => {
    if (retryAction.current) retryAction.current();
  }, []);

  const lastAgent = [...messages].reverse().find((message) => message.role === 'agent');

  return {
    data: {
      messages,
      problem,
      progress,
      finished,
      highlighted,
      suggestions: status === 'sending' ? [] : (lastAgent?.suggestedAnswers ?? []),
    },
    status,
    pendingAction,
    error,
    actions: {
      answer: (text: string) => send('answer', text),
      finish: () => send('finish'),
      retry,
      clearHighlight: () => useInterviewStore.getState().clearHighlight(),
    },
  };
}
