'use client';

import { useTranslations } from 'next-intl';
import type { ReactNode } from 'react';
import { cardClass, primaryButtonClass, secondaryButtonClass } from './styles';

export function LoadingBlock({ lines = 3 }: { lines?: number }) {
  const t = useTranslations('discovery.common');
  return (
    <div className={cardClass} aria-busy="true" role="status">
      <span className="sr-only">{t('loading')}</span>
      {Array.from({ length: lines }).map((_, index) => (
        <div key={index} className="mb-2 h-3 animate-pulse rounded-md bg-muted motion-reduce:animate-none" style={{ width: `${90 - index * 15}%` }} />
      ))}
    </div>
  );
}

export function ErrorBlock({ message, onRetry }: { message: string; onRetry?: () => void }) {
  const t = useTranslations('discovery.common');
  return (
    <div role="alert" className={`${cardClass} border-destructive`}>
      <p className="mb-3 text-sm font-medium text-destructive">{message}</p>
      {onRetry ? (
        <button type="button" className={secondaryButtonClass} onClick={onRetry}>
          {t('retry')}
        </button>
      ) : null}
    </div>
  );
}

export function EmptyBlock({ title, body, action }: { title: string; body: string; action?: ReactNode }) {
  return (
    <div className={`${cardClass} text-center`}>
      <h2 className="mb-1 text-base font-semibold">{title}</h2>
      <p className="mb-4 text-sm text-muted-foreground">{body}</p>
      {action}
    </div>
  );
}

export function PageHeader({ eyebrow, title, description, actions }: { eyebrow: string; title: string; description?: string; actions?: ReactNode }) {
  return (
    <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
      <div className="min-w-0 max-w-3xl">
        <p className="text-xs font-medium uppercase tracking-wider text-primary">{eyebrow}</p>
        <h1 className="mt-1 text-2xl font-bold tracking-tight">{title}</h1>
        {description ? <p className="mt-1 text-sm text-muted-foreground">{description}</p> : null}
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-2">{actions}</div> : null}
    </div>
  );
}

export { primaryButtonClass };
