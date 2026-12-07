'use client';

import { useTranslations } from 'next-intl';
import { useEffect, useRef, type FormEvent, type KeyboardEvent } from 'react';
import type { InterviewMessage } from '@/contracts/discovery';
import { BrandLogo } from '@/components/brand';
import { AiBadge } from '../shared/AiBadge';
import { cardClass, inputClass, primaryButtonClass } from '../shared/styles';

export interface ChatPanelProps {
  messages: InterviewMessage[];
  thinking: boolean;
  disabled: boolean;
  draft: string;
  onDraftChange: (value: string) => void;
  onSubmit: () => void;
}

function bubbleClass(message: InterviewMessage): string {
  if (message.role === 'user') return 'ms-auto max-w-[85%] rounded-se-sm bg-primary text-primary-foreground';
  if (message.kind === 'clarification') return 'min-w-0 rounded-ss-sm border border-warning/60 border-s-4 bg-warning/10 text-text';
  if (message.kind === 'summary') return 'min-w-0 rounded-ss-sm border border-primary/40 bg-accent text-accent-foreground';
  return 'min-w-0 rounded-ss-sm bg-accent text-accent-foreground';
}

export function ChatPanel({ messages, thinking, disabled, draft, onDraftChange, onSubmit }: ChatPanelProps) {
  const t = useTranslations('discovery.interview');
  const logRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const log = logRef.current;
    if (log) log.scrollTop = log.scrollHeight;
  }, [messages.length, thinking]);

  function submit(event?: FormEvent) {
    event?.preventDefault();
    if (!draft.trim() || disabled) return;
    onSubmit();
  }

  function onKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      submit();
    }
  }

  return (
    <section className={`${cardClass} flex min-h-[24rem] flex-col p-0 tablet:p-0`} aria-label={t('logLabel')}>
      <div ref={logRef} role="log" aria-live="polite" aria-label={t('logLabel')} className="flex max-h-[60vh] min-h-72 flex-1 flex-col gap-3 overflow-y-auto p-4">
        {messages.map((message) => {
          const bubble = (
            <article key={message.id} className={`rounded-lg px-3.5 py-2.5 text-sm leading-relaxed duration-300 animate-in fade-in slide-in-from-bottom-1 ${bubbleClass(message)}`}>
              <header className="mb-1 flex flex-wrap items-center gap-2 text-xs font-semibold opacity-80">
                <span>{message.role === 'agent' ? t('agentName') : t('you')}</span>
                {message.kind === 'clarification' ? <span>· {t('clarification')}</span> : null}
                {message.kind === 'summary' ? <span>· {t('summary')}</span> : null}
                {message.role === 'agent' ? <AiBadge origin={message.origin} /> : null}
              </header>
              <p className="whitespace-pre-wrap" dir="auto">
                {message.text}
              </p>
            </article>
          );
          if (message.role !== 'agent') return bubble;
          return (
            <div key={message.id} className="me-auto flex max-w-[85%] items-start gap-2">
              <BrandLogo variant="symbol" tone="reversed" size={32} clearSpace={false} decorative className="rounded-full bg-sidebar" />
              {bubble}
            </div>
          );
        })}
        {thinking ? (
          <div className="me-auto max-w-[85%] rounded-lg rounded-ss-sm border border-border bg-surface px-3.5 py-2.5 text-sm text-muted" role="status">
            <span className="me-2 inline-block h-2 w-2 animate-pulse rounded-full bg-primary motion-reduce:animate-none" aria-hidden="true" />
            {t('thinking')}
          </div>
        ) : null}
      </div>
      <form onSubmit={submit} className="flex items-end gap-2 border-t border-border p-3">
        <label htmlFor="interview-answer" className="sr-only">
          {t('placeholder')}
        </label>
        <textarea
          id="interview-answer"
          rows={2}
          dir="auto"
          value={draft}
          onChange={(event) => onDraftChange(event.target.value)}
          onKeyDown={onKeyDown}
          placeholder={t('placeholder')}
          className={`${inputClass} resize-none`}
          disabled={disabled}
        />
        <button type="submit" className={primaryButtonClass} disabled={disabled || !draft.trim()}>
          {t('send')}
        </button>
      </form>
    </section>
  );
}
