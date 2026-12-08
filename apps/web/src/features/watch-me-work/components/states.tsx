'use client';
/**
 * Loading / empty / error / origin badge for Watch Me Work pages. Owner: Member 4.
 * Temporary: swap for M1's shared Skeleton, EmptyState, ErrorState and AiBadge
 * (src/components/shared, release 0.3). Same props shape, so the swap is an import change.
 */
import type { ReactNode } from 'react';
import { useLocale, useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';

export function Skeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div aria-busy="true" className="flex flex-col gap-2">
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="h-10 animate-pulse rounded-lg bg-muted/15 motion-reduce:animate-none" />
      ))}
    </div>
  );
}

export function EmptyState({ title, body, action }: { title: string; body?: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-dashed border-border px-6 py-12 text-center">
      <h2 className="text-lg font-semibold">{title}</h2>
      {body && <p className="max-w-md text-sm text-muted">{body}</p>}
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

/**
 * Error text for an ErrorCode. Server messages are English, so they are added only in the
 * English UI; the Arabic UI shows the translated code alone (no mixed-language sentences).
 */
export function useErrorText(): (code: ErrorCode, message?: string | null) => string {
  const t = useTranslations('wmw');
  const locale = useLocale();
  return (code, message) => (message && locale === 'en' ? `${t(`errors.${code}`)} ${message}` : t(`errors.${code}`));
}

export function ErrorState({ code, onRetry }: { code: ErrorCode; onRetry?: () => void }) {
  const t = useTranslations('wmw');
  return (
    <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-lg border bg-surface border-error px-4 py-3">
      <p className="text-sm text-error">{t(`errors.${code}`)}</p>
      {onRetry && (
        <button type="button" onClick={onRetry} className="rounded-md border border-border px-3 py-1 text-sm hover:border-primary">
          {t('common.retry')}
        </button>
      )}
    </div>
  );
}

/** "Simulated" for mock data, "AI-generated" for live model output; nothing otherwise. */
export function OriginBadge({ origin }: { origin: string | null | undefined }) {
  const t = useTranslations('wmw.common');
  if (origin !== 'simulated' && origin !== 'ai') return null;
  return (
    <span
      className={`rounded-full px-2 py-0.5 text-xs font-semibold ${
        origin === 'simulated' ? 'bg-warning/15 text-warning' : 'bg-accent text-accent-foreground'
      }`}
    >
      {origin === 'simulated' ? t('simulated') : t('aiGenerated')}
    </span>
  );
}
