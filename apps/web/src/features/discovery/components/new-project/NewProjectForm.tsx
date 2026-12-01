'use client';

import { useLocale, useTranslations } from 'next-intl';
import { useState, type FormEvent, type ReactNode } from 'react';
import type { Locale } from '@/contracts/common';
import type { NewProjectInput } from '@/contracts/project';
import { PREFILL } from '../../mocks';
import { PageHeader } from '../shared/StateViews';
import { cardClass, inputClass, labelClass, primaryButtonClass } from '../shared/styles';
import { DemoPrefillButton } from './DemoPrefillButton';

export const INDUSTRIES = ['healthcare', 'government', 'finance', 'retail', 'energy', 'education', 'transport', 'other'] as const;

export const LIMITS = { name: 120, organization: 120, initialProblem: 1000, desiredOutcome: 500, notes: 1000 };

export interface NewProjectValues {
  name: string;
  organization: string;
  industry: string;
  initialProblem: string;
  desiredOutcome: string;
  notes: string;
}

type FieldKey = keyof NewProjectValues;
type ErrorKey = 'nameRequired' | 'organizationRequired' | 'industryRequired' | 'initialProblemRequired' | 'desiredOutcomeRequired' | 'tooLong';

const EMPTY: NewProjectValues = { name: '', organization: '', industry: '', initialProblem: '', desiredOutcome: '', notes: '' };

export function validateNewProject(values: NewProjectValues): Partial<Record<FieldKey, ErrorKey>> {
  const errors: Partial<Record<FieldKey, ErrorKey>> = {};
  if (!values.name.trim()) errors.name = 'nameRequired';
  if (!values.organization.trim()) errors.organization = 'organizationRequired';
  if (!values.industry) errors.industry = 'industryRequired';
  if (values.initialProblem.trim().length < 20) errors.initialProblem = 'initialProblemRequired';
  if (!values.desiredOutcome.trim()) errors.desiredOutcome = 'desiredOutcomeRequired';
  for (const key of Object.keys(LIMITS) as (keyof typeof LIMITS)[]) {
    if (!errors[key] && values[key].length > LIMITS[key]) errors[key] = 'tooLong';
  }
  return errors;
}

export interface NewProjectFormProps {
  onSubmit: (input: NewProjectInput, demo?: 'A' | 'C') => void;
  submitting: boolean;
  failed: boolean;
}

export function NewProjectForm({ onSubmit, submitting, failed }: NewProjectFormProps) {
  const t = useTranslations('discovery.newProject');
  const locale = useLocale() as Locale;
  const [values, setValues] = useState<NewProjectValues>(EMPTY);
  const [touched, setTouched] = useState<Partial<Record<FieldKey, boolean>>>({});
  const [submitted, setSubmitted] = useState(false);
  const [demo, setDemo] = useState<'A' | 'C' | undefined>(undefined);

  const errors = validateNewProject(values);
  const visibleError = (key: FieldKey) => (submitted || touched[key] ? errors[key] : undefined);
  const errorText = (key: FieldKey) => {
    const code = visibleError(key);
    if (!code) return undefined;
    return code === 'tooLong' ? t('errors.tooLong', { max: LIMITS[key as keyof typeof LIMITS] }) : t(`errors.${code}`);
  };

  function change(key: FieldKey, value: string) {
    setValues((previous) => ({ ...previous, [key]: value }));
  }

  function prefill(choice: 'A' | 'C') {
    const data = PREFILL[choice][locale];
    setValues({ ...EMPTY, ...data, notes: data.notes ?? '' });
    setTouched({});
    setDemo(choice);
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    setSubmitted(true);
    if (Object.keys(errors).length > 0) {
      const first = Object.keys(errors)[0];
      document.getElementById(`np-${first}`)?.focus();
      return;
    }
    onSubmit(
      {
        name: values.name.trim(),
        organization: values.organization.trim(),
        industry: values.industry,
        initialProblem: values.initialProblem.trim(),
        desiredOutcome: values.desiredOutcome.trim(),
        notes: values.notes.trim() ? values.notes.trim() : undefined,
      },
      demo,
    );
  }

  function field(key: FieldKey, label: string, control: (props: Record<string, unknown>) => ReactNode, hint?: string, optional = false) {
    const message = errorText(key);
    const describedBy = [hint ? `np-${key}-hint` : '', message ? `np-${key}-error` : ''].filter(Boolean).join(' ') || undefined;
    return (
      <div className="flex flex-col gap-1.5">
        <label htmlFor={`np-${key}`} className={labelClass}>
          {label}
          {optional ? null : <span className="text-destructive" aria-hidden="true"> *</span>}
        </label>
        {control({
          id: `np-${key}`,
          name: key,
          value: values[key],
          'aria-invalid': message ? true : undefined,
          'aria-describedby': describedBy,
          'aria-required': optional ? undefined : true,
          onBlur: () => setTouched((previous) => ({ ...previous, [key]: true })),
          disabled: submitting,
        })}
        {hint ? (
          <p id={`np-${key}-hint`} className="text-xs text-muted-foreground">
            {hint}
          </p>
        ) : null}
        {message ? (
          <p id={`np-${key}-error`} className="text-xs font-medium text-destructive">
            {message}
          </p>
        ) : null}
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl">
      <PageHeader
        eyebrow={t('eyebrow')}
        title={t('title')}
        description={t('description')}
        actions={
          <div className="flex flex-wrap items-center gap-2" aria-label={t('prefill')} role="group">
            <span className="text-xs text-muted-foreground">{t('prefill')}:</span>
            <DemoPrefillButton demo="A" onPrefill={prefill} disabled={submitting} />
            <DemoPrefillButton demo="C" onPrefill={prefill} disabled={submitting} />
          </div>
        }
      />
      <form noValidate onSubmit={submit} className={`${cardClass} flex flex-col gap-5`}>
        <div className="grid gap-5 sm:grid-cols-2">
          {field('name', t('name'), (props) => (
            <input {...props} className={inputClass} dir="auto" maxLength={LIMITS.name + 20} onChange={(event) => change('name', event.target.value)} />
          ))}
          {field('organization', t('organization'), (props) => (
            <input {...props} className={inputClass} dir="auto" onChange={(event) => change('organization', event.target.value)} />
          ))}
          {field('industry', t('industry'), (props) => (
            <select {...props} className={inputClass} onChange={(event) => change('industry', event.target.value)}>
              <option value="">{t('industryPlaceholder')}</option>
              {INDUSTRIES.map((industry) => (
                <option key={industry} value={industry}>
                  {t(`industries.${industry}`)}
                </option>
              ))}
            </select>
          ))}
          {field('desiredOutcome', t('desiredOutcome'), (props) => (
            <input {...props} className={inputClass} dir="auto" onChange={(event) => change('desiredOutcome', event.target.value)} />
          ))}
        </div>
        {field(
          'initialProblem',
          t('initialProblem'),
          (props) => <textarea {...props} rows={4} className={inputClass} dir="auto" onChange={(event) => change('initialProblem', event.target.value)} />,
          t('initialProblemHint'),
        )}
        {field(
          'notes',
          t('notes'),
          (props) => <textarea {...props} rows={2} className={inputClass} dir="auto" onChange={(event) => change('notes', event.target.value)} />,
          undefined,
          true,
        )}
        {failed ? (
          <p role="alert" className="text-sm font-medium text-destructive">
            {t('errors.createFailed')}
          </p>
        ) : null}
        <div className="flex justify-end">
          <button type="submit" className={primaryButtonClass} disabled={submitting} aria-busy={submitting || undefined}>
            {submitting ? t('submitting') : t('submit')}
          </button>
        </div>
      </form>
    </div>
  );
}
