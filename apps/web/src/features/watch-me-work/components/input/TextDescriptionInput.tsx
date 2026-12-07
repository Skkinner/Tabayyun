'use client';
/**
 * TextDescriptionInput — description (≥ 40 chars), tools, inputs, expected output.
 * WBS 4.3.1. Owner: Member 4. Frequency and manual duration live in the studio (they apply to
 * every mode).
 */
import { useId } from 'react';
import { useTranslations } from 'next-intl';
import { MIN_TEXT_CHARS } from '../../services/savings';
import type { TextDraft } from '../../services/inputDraft';
import { TagInput } from '../new/TagInput';

export interface TextDescriptionInputProps {
  value: TextDraft;
  onChange(next: TextDraft): void;
  /** Show the "too short" message (after the first Analyze attempt or on blur). */
  showErrors?: boolean;
}

export const fieldCls =
  'w-full rounded-lg border border-border bg-background px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring';

export function TextDescriptionInput({ value, onChange, showErrors }: TextDescriptionInputProps) {
  const t = useTranslations('wmw.input.text');
  const id = useId();
  const n = value.description.trim().length;
  const short = showErrors && n < MIN_TEXT_CHARS;
  const set = <K extends keyof TextDraft>(k: K, v: TextDraft[K]) => onChange({ ...value, [k]: v });

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-col gap-1.5">
        <label htmlFor={`${id}-desc`} className="text-sm font-semibold">
          {t('description')}
        </label>
        <textarea
          id={`${id}-desc`}
          rows={5}
          dir="auto"
          maxLength={4000}
          className={`${fieldCls} ${short ? 'border-error' : ''}`}
          placeholder={t('descriptionPlaceholder')}
          value={value.description}
          onChange={(e) => set('description', e.target.value)}
          aria-invalid={short || undefined}
          aria-describedby={`${id}-count`}
        />
        <small id={`${id}-count`} className={`text-xs ${short ? 'text-error' : 'text-muted'}`} role={short ? 'alert' : undefined}>
          {n < MIN_TEXT_CHARS ? t('minChars', { count: n, min: MIN_TEXT_CHARS }) : t('chars', { count: n })}
        </small>
      </div>

      <TagInput
        label={t('tools')}
        hint={t('toolsHint')}
        placeholder={t('toolsPlaceholder')}
        value={value.tools}
        onChange={(tools) => set('tools', tools)}
      />

      <div className="grid gap-4 tablet:grid-cols-2">
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-in`} className="text-sm font-semibold">
            {t('inputs')}
          </label>
          <input
            id={`${id}-in`}
            dir="auto"
            maxLength={500}
            className={fieldCls}
            placeholder={t('inputsPlaceholder')}
            value={value.inputs}
            onChange={(e) => set('inputs', e.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <label htmlFor={`${id}-out`} className="text-sm font-semibold">
            {t('expectedOutput')}
          </label>
          <input
            id={`${id}-out`}
            dir="auto"
            maxLength={500}
            className={fieldCls}
            placeholder={t('expectedOutputPlaceholder')}
            value={value.expectedOutput}
            onChange={(e) => set('expectedOutput', e.target.value)}
          />
        </div>
      </div>
    </div>
  );
}
