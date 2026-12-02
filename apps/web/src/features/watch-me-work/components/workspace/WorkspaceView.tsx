'use client';
/** WorkspaceView — P13 /automations composed from the workspace components. Owner: Member 4. */
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { useWorkflows } from '../../hooks/useWorkflows';
import { EmptyState, ErrorState, OriginBadge, Skeleton } from '../states';
import { StatusFilter } from './StatusFilter';
import { WorkflowTable } from './WorkflowTable';
import { WorkspaceKpis } from './WorkspaceKpis';

export function WorkspaceView() {
  const t = useTranslations('wmw.workspace');
  const { data, status, error, origin, filter, setFilter, refresh } = useWorkflows();

  const newButton = (
    <Link
      href="/automations/new"
      className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:opacity-90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
    >
      {t('newWorkflow')}
    </Link>
  );

  return (
    <div className="flex flex-col gap-5">
      <header className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="flex items-center gap-2 text-2xl font-bold">
            {t('heading')} <OriginBadge origin={origin} />
          </h1>
          <p className="text-sm text-muted-foreground">{t('intro')}</p>
        </div>
        {newButton}
      </header>

      {status === 'success' && filter === 'all' && <WorkspaceKpis workflows={data} />}

      <div className="flex justify-end">
        <StatusFilter value={filter} onChange={setFilter} />
      </div>

      {status === 'loading' && <Skeleton rows={4} />}
      {status === 'error' && error && <ErrorState code={error.code} onRetry={() => void refresh()} />}
      {status === 'empty' &&
        (filter === 'all' ? (
          <EmptyState title={t('emptyTitle')} body={t('emptyBody')} action={newButton} />
        ) : (
          <EmptyState title={t('emptyFiltered')} />
        ))}
      {status === 'success' && <WorkflowTable workflows={data} />}
    </div>
  );
}
