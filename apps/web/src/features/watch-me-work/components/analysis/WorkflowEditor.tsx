'use client';
/**
 * WorkflowEditor — the extracted steps, editable: # · step · app · input · output · evidence ·
 * certainty · repeat · duration; add / edit / reorder / delete; confirm inferred steps.
 * Cards instead of a wide table so it works at 375 px. WBS 4.4.3. Owner: Member 4.
 */
import { ArrowDown, ArrowUp, Check, FileText, Image as ImageIcon, Plus, Repeat, Trash2, Video } from 'lucide-react';
import { useId } from 'react';
import { useTranslations } from 'next-intl';
import type { WorkflowStep } from '@/contracts/watch-me-work';
import { addStep, confirmStep, deleteStep, editStep, moveStep, type StepField } from '../../services/stepsEdit';
import { fieldCls } from '../input/TextDescriptionInput';

export interface WorkflowEditorProps {
  steps: WorkflowStep[];
  /** repetitionGroup id → times the loop repeats */
  repeatCounts: Record<string, number>;
  selectedId: string | null;
  onSelect(id: string): void;
  onChange(steps: WorkflowStep[]): void;
}

const iconBtn =
  'rounded-md border border-border p-1.5 hover:border-primary disabled:cursor-not-allowed disabled:opacity-40 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-1';

function SourceIcons({ step }: { step: WorkflowStep }) {
  const t = useTranslations('wmw.analysis.evidence.source');
  const sources = Array.from(new Set(step.evidence.map((e) => e.source)));
  return (
    <span className="flex items-center gap-1 text-muted">
      {sources.map((s) => (
        <span key={s} title={t(s)} className="flex items-center">
          {s === 'text' && <FileText aria-label={t(s)} className="size-4" />}
          {s === 'screenshots' && <ImageIcon aria-label={t(s)} className="size-4" />}
          {s === 'video' && <Video aria-label={t(s)} className="size-4" />}
        </span>
      ))}
    </span>
  );
}

export function WorkflowEditor({ steps, repeatCounts, selectedId, onSelect, onChange }: WorkflowEditorProps) {
  const t = useTranslations('wmw.analysis.editor');
  const uid = useId();
  const set = (id: string, field: StepField, value: string) => onChange(editStep(steps, id, field, value));

  return (
    <section aria-labelledby={`${uid}-title`} className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id={`${uid}-title`} className="text-lg font-semibold">
          {t('title', { count: steps.length })}
        </h2>
        <button
          type="button"
          onClick={() => {
            const r = addStep(steps);
            onChange(r.steps);
            onSelect(r.id);
          }}
          className="flex items-center gap-1 rounded-md border border-border px-3 py-1.5 text-sm hover:border-primary"
        >
          <Plus aria-hidden className="size-4" /> {t('add')}
        </button>
      </div>

      <ol className="ms-3.5 flex flex-col gap-3 border-s-2 border-border ps-6">
        {steps.map((s, i) => {
          const active = s.id === selectedId;
          const inferred = s.certainty === 'inferred';
          const f = `${uid}-${s.id}`;
          return (
            <li
              key={s.id}
              data-testid={`step-${s.order}`}
              onFocusCapture={() => onSelect(s.id)}
              onClick={() => onSelect(s.id)}
              className={`relative flex flex-col gap-2 rounded-lg border bg-surface p-3 transition-colors ${
                active ? 'border-primary ring-1 ring-primary' : inferred ? 'border-warning' : 'border-border'
              }`}
            >
              <div className="flex flex-wrap items-center gap-2">
                {/* Diamond on the baseline: filled = observed or confirmed, outline = inferred. */}
                <span
                  className={`absolute -start-[39px] top-3 flex size-7 rotate-45 items-center justify-center ring-4 ring-background ${
                    inferred
                      ? 'border-2 border-warning bg-surface text-warning'
                      : s.certainty === 'user_confirmed'
                        ? 'bg-success text-primary-foreground'
                        : 'bg-primary text-primary-foreground'
                  }`}
                >
                  <span className="-rotate-45 text-xs font-bold tabular">{s.order}</span>
                </span>
                <span
                  className={`flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-semibold ${
                    inferred
                      ? 'bg-warning/15 text-warning'
                      : s.certainty === 'user_confirmed'
                        ? 'bg-success/15 text-success'
                        : 'bg-muted/15 text-muted'
                  }`}
                >
                  {s.certainty === 'user_confirmed' && <Check aria-hidden className="size-3.5" />}
                  {t(`certainty.${s.certainty}`)}
                </span>
                {s.repeated && (
                  <span className="flex items-center gap-1 rounded-full bg-accent px-2 py-0.5 text-xs font-semibold text-accent-foreground">
                    <Repeat aria-hidden className="size-3.5" />
                    {s.repetitionGroup && repeatCounts[s.repetitionGroup]
                      ? t('repeatedTimes', { count: repeatCounts[s.repetitionGroup] ?? 0 })
                      : t('repeated')}
                  </span>
                )}
                <SourceIcons step={s} />
                <span className="ms-auto flex items-center gap-1">
                  {inferred && (
                    <button
                      type="button"
                      onClick={() => onChange(confirmStep(steps, s.id))}
                      className="flex items-center gap-1 rounded-md bg-warning px-2 py-1 text-xs font-semibold text-background hover:opacity-90"
                    >
                      <Check aria-hidden className="size-3.5" /> {t('confirm')}
                    </button>
                  )}
                  <button type="button" className={iconBtn} disabled={i === 0} onClick={() => onChange(moveStep(steps, s.id, -1))} aria-label={t('up', { n: s.order })}>
                    <ArrowUp aria-hidden className="size-4" />
                  </button>
                  <button
                    type="button"
                    className={iconBtn}
                    disabled={i === steps.length - 1}
                    onClick={() => onChange(moveStep(steps, s.id, 1))}
                    aria-label={t('down', { n: s.order })}
                  >
                    <ArrowDown aria-hidden className="size-4" />
                  </button>
                  <button
                    type="button"
                    className={`${iconBtn} hover:border-error`}
                    onClick={() => onChange(deleteStep(steps, s.id))}
                    aria-label={t('delete', { n: s.order })}
                  >
                    <Trash2 aria-hidden className="size-4" />
                  </button>
                </span>
              </div>

              <div className="grid gap-2 tablet:grid-cols-[2fr_1fr_6rem]">
                <label className="flex flex-col gap-1 text-xs font-semibold text-muted" htmlFor={`${f}-d`}>
                  {t('description')}
                  <input
                    id={`${f}-d`}
                    dir="auto"
                    maxLength={300}
                    value={s.description}
                    onChange={(e) => set(s.id, 'description', e.target.value)}
                    className={`${fieldCls} ${s.description.trim() ? '' : 'border-error'}`}
                  />
                </label>
                <label className="flex flex-col gap-1 text-xs font-semibold text-muted" htmlFor={`${f}-a`}>
                  {t('application')}
                  <input
                    id={`${f}-a`}
                    dir="auto"
                    maxLength={80}
                    value={s.application}
                    onChange={(e) => set(s.id, 'application', e.target.value)}
                    className={`${fieldCls} ${s.application.trim() ? '' : 'border-error'}`}
                  />
                </label>
                <label className="flex flex-col gap-1 text-xs font-semibold text-muted" htmlFor={`${f}-s`}>
                  {t('seconds')}
                  <input
                    id={`${f}-s`}
                    inputMode="decimal"
                    dir="ltr"
                    value={s.estimatedSeconds ?? ''}
                    onChange={(e) => set(s.id, 'estimatedSeconds', e.target.value)}
                    className={fieldCls}
                  />
                </label>
              </div>
              <div className="grid gap-2 tablet:grid-cols-2">
                <label className="flex flex-col gap-1 text-xs font-semibold text-muted" htmlFor={`${f}-i`}>
                  {t('input')}
                  <input
                    id={`${f}-i`}
                    dir="auto"
                    maxLength={200}
                    value={s.input ?? ''}
                    onChange={(e) => set(s.id, 'input', e.target.value)}
                    className={fieldCls}
                  />
                </label>
                <label className="flex flex-col gap-1 text-xs font-semibold text-muted" htmlFor={`${f}-o`}>
                  {t('output')}
                  <input
                    id={`${f}-o`}
                    dir="auto"
                    maxLength={200}
                    value={s.output ?? ''}
                    onChange={(e) => set(s.id, 'output', e.target.value)}
                    className={fieldCls}
                  />
                </label>
              </div>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
