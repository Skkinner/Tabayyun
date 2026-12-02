'use client';
/**
 * RoutePending — shell for Watch Me Work routes that are scheduled later in the sprint
 * (input D2–D3, analysis D4–D5, opportunities/test/results D5–D6). Owner: Member 4.
 * Keeps every route reachable from Day 1 (WBS 4.1.2) with a real heading and a way back.
 */
import Link from 'next/link';
import { useTranslations } from 'next-intl';

export type PendingRoute = 'input' | 'analysis' | 'opportunities' | 'test' | 'results';

export function RoutePending({ route, workflowId }: { route: PendingRoute; workflowId: string }) {
  const t = useTranslations('wmw');
  return (
    <div className="flex flex-col gap-4">
      <nav aria-label="Breadcrumb" className="text-sm text-muted-foreground">
        <Link href="/automations" className="hover:underline">
          {t('title')}
        </Link>
        <span className="mx-2" aria-hidden>
          /
        </span>
        <span className="font-mono text-xs" dir="ltr">
          {workflowId}
        </span>
      </nav>
      <h1 className="text-2xl font-bold">{t(`routes.${route}`)}</h1>
      <p className="max-w-prose rounded-xl border border-dashed border-border px-4 py-6 text-sm text-muted-foreground">
        {t('common.notYet')}
      </p>
    </div>
  );
}
