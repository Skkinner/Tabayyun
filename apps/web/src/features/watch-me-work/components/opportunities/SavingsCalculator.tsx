'use client';
/**
 * SavingsCalculator — the four numbers behind the estimate: seconds per run, runs per day,
 * working days per week, share removed by the automation. Accepts Arabic-Indic digits.
 * weekly = s × n × d ÷ 3600; savings = weekly × %. WBS 4.5.1. Owner: Member 4.
 */
import { useId } from 'react';
import { useTranslations } from 'next-intl';
import { fieldCls } from '../input/TextDescriptionInput';

export interface CalcDraft {
  seconds: string;
  perDay: string;
  days: string;
  reductionPct: string;
}
export interface CalcValues {
  seconds: number;
  perDay: number;
  days: number;
  reductionPct: number;
}
export type CalcErrors = Partial<Record<keyof CalcDraft, true>>;

const toWestern = (raw: string) => raw.trim().replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660)).replace(/[,٬]/g, '').replace('٫', '.');

function num(raw: string): number | null {
  const w = toWestern(raw);
  return /^\d+(\.\d+)?$/.test(w) ? Number(w) : null;
}

/** Valid numbers, or the fields that are wrong. */
export function parseCalc(d: CalcDraft): { values: CalcValues | null; errors: CalcErrors } {
  const seconds = num(d.seconds);
  const perDay = num(d.perDay);
  const days = num(d.days);
  const reductionPct = num(d.reductionPct);
  const errors: CalcErrors = {};
  if (seconds == null || seconds <= 0) errors.seconds = true;
  if (perDay == null || perDay <= 0) errors.perDay = true;
  if (days == null || days <= 0 || days > 7) errors.days = true;
  if (reductionPct == null || reductionPct > 100) errors.reductionPct = true;
  if (Object.keys(errors).length) return { values: null, errors };
  return { values: { seconds: seconds!, perDay: perDay!, days: days!, reductionPct: reductionPct! }, errors };
}

export interface SavingsCalculatorProps {
  draft: CalcDraft;
  errors: CalcErrors;
  onChange(next: CalcDraft): void;
  onReset(): void;
  changed: boolean;
}

const FIELDS: (keyof CalcDraft)[] = ['seconds', 'perDay', 'days', 'reductionPct'];

export function SavingsCalculator({ draft, errors, onChange, onReset, changed }: SavingsCalculatorProps) {
  const t = useTranslations('wmw.opportunities.calculator');
  const id = useId();
  return (
    <section aria-labelledby={`${id}-title`} className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id={`${id}-title`} className="font-semibold">
          {t('title')}
        </h2>
        {changed && (
          <button type="button" onClick={onReset} className="text-sm text-primary hover:underline">
            {t('reset')}
          </button>
        )}
      </div>
      <div className="grid grid-cols-2 gap-3 tablet:grid-cols-4">
        {FIELDS.map((f) => (
          <label key={f} htmlFor={`${id}-${f}`} className="flex flex-col gap-1 text-xs font-semibold text-muted">
            {t(`field.${f}`)}
            <input
              id={`${id}-${f}`}
              inputMode="decimal"
              dir="ltr"
              value={draft[f]}
              aria-invalid={errors[f] ? true : undefined}
              aria-describedby={errors[f] ? `${id}-${f}-err` : undefined}
              onChange={(e) => onChange({ ...draft, [f]: e.target.value })}
              className={`${fieldCls} ${errors[f] ? 'border-error' : ''}`}
            />
            {errors[f] && (
              <span id={`${id}-${f}-err`} className="font-normal text-error">
                {t(`error.${f}`)}
              </span>
            )}
          </label>
        ))}
      </div>
      <p className="text-xs text-muted">{t('formula')}</p>
    </section>
  );
}
