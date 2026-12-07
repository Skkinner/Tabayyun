'use client';
/**
 * BeforeAfterWorkflow — the steps the employee did by hand, next to the automated routine:
 * what they provide, what the script does (the covered steps), what they check.
 * WBS 4.6.2. Owner: Member 4.
 */
import { Bot, User } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { AutomationOpportunity, AutomationScript, WorkflowStep } from '@/contracts/watch-me-work';

export interface BeforeAfterWorkflowProps {
  steps: WorkflowStep[];
  opportunity: AutomationOpportunity | null;
  script: Pick<AutomationScript, 'entryPoint'>;
}

export function BeforeAfterWorkflow({ steps, opportunity, script }: BeforeAfterWorkflowProps) {
  const t = useTranslations('wmw.results.beforeAfter');
  const covered = new Set(opportunity?.stepIds ?? steps.map((s) => s.id));
  const manualLeft = steps.filter((s) => !covered.has(s.id));
  const after: { who: 'you' | 'script'; text: string }[] = [
    ...(opportunity?.requiredInputs ?? []).map((x) => ({ who: 'you' as const, text: t('provide', { x }) })),
    { who: 'script', text: t('scriptDoes', { name: script.entryPoint, count: steps.filter((s) => covered.has(s.id)).length }) },
    ...manualLeft.map((s) => ({ who: 'you' as const, text: s.description })),
    ...(opportunity?.expectedOutputs ?? []).map((x) => ({ who: 'you' as const, text: t('check', { x }) })),
  ];

  return (
    <section aria-labelledby="wmw-before-after" className="flex flex-col gap-3">
      <h2 id="wmw-before-after" className="font-semibold">
        {t('title')}
      </h2>
      <div className="grid gap-4 tablet:grid-cols-2">
        <div className="rounded-lg border bg-surface border-border p-4">
          <h3 className="mb-2 text-sm font-semibold text-muted">{t('before', { count: steps.length })}</h3>
          <ol className="flex flex-col gap-1.5 text-sm">
            {steps.map((s) => (
              <li key={s.id} dir="auto" className={covered.has(s.id) ? '' : 'font-semibold'}>
                {s.order}. {s.description} <span className="text-muted">· {s.application}</span>
              </li>
            ))}
          </ol>
        </div>
        <div className="rounded-lg border bg-surface border-primary p-4">
          <h3 className="mb-2 text-sm font-semibold text-muted">{t('after', { count: after.length })}</h3>
          <ol className="flex flex-col gap-1.5 text-sm">
            {after.map((a, i) => (
              <li key={`${a.who}-${i}`} dir="auto" className="flex items-start gap-2">
                {a.who === 'script' ? (
                  <Bot aria-label={t('script')} className="mt-0.5 size-4 shrink-0 text-primary" />
                ) : (
                  <User aria-label={t('you')} className="mt-0.5 size-4 shrink-0 text-muted" />
                )}
                <span className={a.who === 'script' ? 'font-semibold' : ''}>{a.text}</span>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}
