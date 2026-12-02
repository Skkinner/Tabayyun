'use client';
/** NewWorkflowView — P14a /automations/new: form → create → input studio. Owner: Member 4. */
import { useRouter } from 'next/navigation';
import { useState } from 'react';
import { useTranslations } from 'next-intl';
import { useWorkflows } from '../../hooks/useWorkflows';
import type { NewWorkflow } from '../../services/wmw.service';
import { NewWorkflowForm } from './NewWorkflowForm';

export function NewWorkflowView() {
  const t = useTranslations('wmw');
  const router = useRouter();
  const { create } = useWorkflows();
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const onSubmit = async (input: NewWorkflow) => {
    setSubmitting(true);
    setSubmitError(null);
    const res = await create(input);
    if (res.ok) {
      router.push(`/automations/${encodeURIComponent(res.workflow.id)}/input`);
      return;
    }
    setSubmitError(t(`errors.${res.code}`));
    setSubmitting(false);
  };

  return (
    <div className="flex flex-col gap-5">
      <header>
        <h1 className="text-2xl font-bold">{t('new.heading')}</h1>
        <p className="text-sm text-muted-foreground">{t('new.intro')}</p>
      </header>
      <NewWorkflowForm submitting={submitting} submitError={submitError} onSubmit={onSubmit} />
    </div>
  );
}
