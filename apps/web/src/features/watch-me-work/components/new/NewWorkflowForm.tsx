'use client';
/**
 * NewWorkflowForm — P14a Create workflow (WBS 4.2.1). Owner: Member 4.
 * Presentational: validates locally and hands a NewWorkflow to `onSubmit`; the page calls the
 * hook and navigates. Errors appear under each field after the first submit or on blur.
 */
import { useId, useState, type FormEvent, type ReactNode } from 'react';
import { useTranslations } from 'next-intl';
import type { NewWorkflow } from '../../services/wmw.service';
import { DemoPrefill } from './DemoPrefill';
import { TagInput } from './TagInput';
import {
  CATEGORIES,
  DEMO_B_VALUES,
  EMPTY_VALUES,
  toNewWorkflow,
  validateNewWorkflow,
  type FieldKey,
  type NewWorkflowValues,
} from './validation';

export interface NewWorkflowFormProps {
  initial?: Partial<NewWorkflowValues>;
  submitting?: boolean;
  /** Message to show above the button when the save failed (already translated). */
  submitError?: string | null;
  onSubmit(input: NewWorkflow): void;
}

const inputCls =
  'w-full rounded-lg border bg-background px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring';

function Field({
  id,
  label,
  optional,
  error,
  children,
}: {
  id: string;
  label: string;
  optional?: string;
  error?: string;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-semibold">
        {label}
        {optional && <span className="ms-1 font-normal text-muted-foreground">({optional})</span>}
      </label>
      {children}
      {error && (
        <small id={`${id}-err`} className="text-xs text-destructive" role="alert">
          {error}
        </small>
      )}
    </div>
  );
}

export function NewWorkflowForm({ initial, submitting = false, submitError, onSubmit }: NewWorkflowFormProps) {
  const t = useTranslations('wmw');
  const id = useId();
  const [values, setValues] = useState<NewWorkflowValues>({ ...EMPTY_VALUES, ...initial });
  const [touched, setTouched] = useState<Partial<Record<FieldKey, boolean>>>({});
  const [submitted, setSubmitted] = useState(false);

  const errors = validateNewWorkflow(values);
  const show = (k: FieldKey) => (submitted || touched[k]) && errors[k];
  const msg = (k: FieldKey) => {
    const key = show(k);
    return key ? t(`new.validation.${key}`) : undefined;
  };
  const set = <K extends keyof NewWorkflowValues>(k: K, v: NewWorkflowValues[K]) => setValues((s) => ({ ...s, [k]: v }));
  const blur = (k: FieldKey) => () => setTouched((s) => ({ ...s, [k]: true }));
  const aria = (k: FieldKey) => ({
    'aria-invalid': show(k) ? true : undefined,
    'aria-describedby': show(k) ? `${id}-${k}-err` : undefined,
  });
  const border = (k: FieldKey) => (show(k) ? 'border-destructive' : 'border-input');

  const submit = (e: FormEvent) => {
    e.preventDefault();
    setSubmitted(true);
    if (Object.keys(errors).length === 0) onSubmit(toNewWorkflow(values));
  };

  return (
    <form noValidate onSubmit={submit} className="flex max-w-3xl flex-col gap-5" aria-busy={submitting || undefined}>
      <div className="flex justify-end">
        <DemoPrefill onPrefill={() => setValues(DEMO_B_VALUES)} />
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        <Field id={`${id}-name`} label={t('new.name')} error={msg('name')}>
          <input
            id={`${id}-name`}
            className={`${inputCls} ${border('name')}`}
            value={values.name}
            placeholder={t('new.namePlaceholder')}
            maxLength={140}
            dir="auto"
            onChange={(e) => set('name', e.target.value)}
            onBlur={blur('name')}
            {...aria('name')}
          />
        </Field>

        <Field id={`${id}-category`} label={t('new.category')} error={msg('category')}>
          <select
            id={`${id}-category`}
            className={`${inputCls} ${border('category')}`}
            value={values.category}
            onChange={(e) => set('category', e.target.value as NewWorkflowValues['category'])}
            onBlur={blur('category')}
            {...aria('category')}
          >
            <option value="" disabled>
              {t('new.categoryPlaceholder')}
            </option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>
                {t(`category.${c}`)}
              </option>
            ))}
          </select>
        </Field>
      </div>

      <TagInput
        label={t('new.applications')}
        hint={t('new.applicationsHint')}
        placeholder={t('new.applicationsPlaceholder')}
        value={values.applications}
        onChange={(v) => set('applications', v)}
        error={msg('applications')}
      />

      <div className="grid gap-5 md:grid-cols-2">
        <Field id={`${id}-perDay`} label={t('new.perDay')} error={msg('perDay')}>
          <input
            id={`${id}-perDay`}
            className={`${inputCls} ${border('perDay')}`}
            inputMode="numeric"
            dir="ltr"
            value={values.perDay}
            onChange={(e) => set('perDay', e.target.value)}
            onBlur={blur('perDay')}
            {...aria('perDay')}
          />
        </Field>
        <Field id={`${id}-workingDays`} label={t('new.workingDays')} error={msg('workingDays')}>
          <input
            id={`${id}-workingDays`}
            className={`${inputCls} ${border('workingDays')}`}
            inputMode="numeric"
            dir="ltr"
            value={values.workingDays}
            onChange={(e) => set('workingDays', e.target.value)}
            onBlur={blur('workingDays')}
            {...aria('workingDays')}
          />
        </Field>
      </div>

      <Field id={`${id}-expectedOutcome`} label={t('new.expectedOutcome')} optional={t('new.optional')} error={msg('expectedOutcome')}>
        <textarea
          id={`${id}-expectedOutcome`}
          className={`${inputCls} ${border('expectedOutcome')} min-h-24`}
          value={values.expectedOutcome}
          placeholder={t('new.expectedOutcomePlaceholder')}
          dir="auto"
          onChange={(e) => set('expectedOutcome', e.target.value)}
          onBlur={blur('expectedOutcome')}
          {...aria('expectedOutcome')}
        />
      </Field>

      {submitError && (
        <p role="alert" className="rounded-lg border border-destructive px-3 py-2 text-sm text-destructive">
          {submitError}
        </p>
      )}

      <div>
        <button
          type="submit"
          disabled={submitting}
          aria-busy={submitting || undefined}
          className="rounded-lg bg-primary px-5 py-2 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
        >
          {submitting ? t('new.saving') : t('new.continue')}
        </button>
      </div>
    </form>
  );
}
