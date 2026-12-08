'use client';
/**
 * LogConsole — the run's log lines (info / warn / error), LTR monospace, newest at the bottom,
 * announced politely to screen readers. WBS 4.6.2. Owner: Member 4.
 */
import { useEffect, useRef } from 'react';
import { useTranslations } from 'next-intl';
import type { AutomationTestResult } from '@/contracts/watch-me-work';

const LEVEL_CLS = { info: 'text-text', warn: 'text-warning', error: 'text-error' } as const;

export function LogConsole({ logs, running }: { logs: AutomationTestResult['logs']; running: boolean }) {
  const t = useTranslations('wmw.lab.logs');
  const box = useRef<HTMLOListElement>(null);
  useEffect(() => {
    if (box.current) box.current.scrollTop = box.current.scrollHeight;
  }, [logs]);

  return (
    <section aria-labelledby="wmw-logs-title" className="flex min-w-0 flex-col gap-2">
      <h2 id="wmw-logs-title" className="font-semibold">
        {t('title')}
      </h2>
      <ol
        ref={box}
        dir="ltr"
        aria-live="polite"
        tabIndex={0}
        className="flex max-h-72 min-h-24 flex-col gap-0.5 overflow-auto rounded-lg border border-border bg-background p-3 text-start font-mono text-xs"
      >
        {logs.map((l, i) => (
          <li key={`${l.at}-${i}`} className={LEVEL_CLS[l.level]}>
            <span className="text-muted">{l.at.slice(11, 19)}</span> <span className="font-semibold uppercase">{l.level}</span>{' '}
            {l.message}
          </li>
        ))}
        {running && <li className="animate-pulse text-muted motion-reduce:animate-none">{t('running')}</li>}
        {!running && !logs.length && <li className="text-muted">{t('empty')}</li>}
      </ol>
    </section>
  );
}
