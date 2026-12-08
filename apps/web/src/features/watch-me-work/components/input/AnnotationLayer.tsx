'use client';
/**
 * AnnotationLayer — draw boxes on a screenshot and add a note to each (WBS 4.8.1, P1). The
 * boxes are stored as fractions of the image and sent with the screenshot; the analysis puts
 * them in the vision prompt as hints ("box from 10% to 40% across …: the invoice number").
 * Used in the input studio (P14). Owner: Member 4.
 *
 * Drag on the image to draw (mouse, pen or touch). Keyboard users add a box with the button
 * and write its note; the box then marks the middle of the image. Boxes use physical
 * left/top on purpose: the screenshot itself is never mirrored in Arabic.
 */
import { Plus, Trash2, X } from 'lucide-react';
import { useId, useRef, useState, type PointerEvent } from 'react';
import { useTranslations } from 'next-intl';
import { boxFromPoints, MAX_ANNOTATIONS, MAX_NOTE_CHARS, type Annotation } from '../../services/inputDraft';
import { fieldCls } from './TextDescriptionInput';

export interface AnnotationLayerProps {
  /** Screenshot number shown to the user (1-based). */
  n: number;
  imageUrl: string;
  annotations: Annotation[];
  onChange(next: Annotation[]): void;
  onClose(): void;
}

type Point = { x: number; y: number };

/** Smallest box kept from a drag (fraction of the image), so a click does not add a box. */
const MIN_SIZE = 0.01;
const DEFAULT_BOX: Omit<Annotation, 'note'> = { x: 0.3, y: 0.4, w: 0.4, h: 0.2 };

const btn =
  'flex items-center gap-1 rounded-md border border-border px-3 py-1.5 text-sm hover:border-primary disabled:cursor-not-allowed disabled:opacity-50';

export function AnnotationLayer({ n, imageUrl, annotations, onChange, onClose }: AnnotationLayerProps) {
  const t = useTranslations('wmw.input.annotate');
  const id = useId();
  const area = useRef<HTMLDivElement>(null);
  const noteRefs = useRef<(HTMLTextAreaElement | null)[]>([]);
  const [start, setStart] = useState<Point | null>(null);
  const [current, setCurrent] = useState<Point | null>(null);
  const full = annotations.length >= MAX_ANNOTATIONS;

  const pointAt = (e: PointerEvent<HTMLDivElement>): Point | null => {
    const r = area.current?.getBoundingClientRect();
    if (!r || r.width <= 0 || r.height <= 0) return null;
    return { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height };
  };

  const add = (box: Omit<Annotation, 'note'>) => {
    const next = [...annotations, { ...box, note: '' }];
    onChange(next);
    // Let the note field render, then put the cursor in it.
    setTimeout(() => noteRefs.current[next.length - 1]?.focus(), 0);
  };

  const onDown = (e: PointerEvent<HTMLDivElement>) => {
    if (full || e.button !== 0) return;
    const p = pointAt(e);
    if (!p) return;
    e.currentTarget.setPointerCapture?.(e.pointerId);
    setStart(p);
    setCurrent(p);
  };
  const onMove = (e: PointerEvent<HTMLDivElement>) => {
    if (start) setCurrent(pointAt(e) ?? current);
  };
  const onUp = (e: PointerEvent<HTMLDivElement>) => {
    if (!start) return;
    const end = pointAt(e) ?? current ?? start;
    const box = boxFromPoints(start, end);
    setStart(null);
    setCurrent(null);
    if (box.w >= MIN_SIZE && box.h >= MIN_SIZE) add(box);
  };

  const drawing = start && current ? boxFromPoints(start, current) : null;
  const pct = (v: number) => `${(v * 100).toFixed(2)}%`;

  return (
    <section aria-labelledby={`${id}-title`} className="flex flex-col gap-3 rounded-lg border bg-surface border-primary p-3">
      <div className="flex items-center justify-between gap-2">
        <h3 id={`${id}-title`} className="font-semibold">
          {t('title', { n })}
        </h3>
        <button type="button" className={btn} onClick={onClose}>
          <X aria-hidden className="size-4" /> {t('done')}
        </button>
      </div>
      <p className="text-sm text-muted">{t('hint')}</p>

      <div
        ref={area}
        data-testid="annotation-area"
        className={`relative touch-none select-none overflow-hidden rounded-lg border border-border ${full ? '' : 'cursor-crosshair'}`}
        onPointerDown={onDown}
        onPointerMove={onMove}
        onPointerUp={onUp}
        onPointerCancel={() => {
          setStart(null);
          setCurrent(null);
        }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element -- local object URL */}
        <img src={imageUrl} alt={t('imageAlt', { n })} draggable={false} className="block h-auto w-full" />
        {annotations.map((a, i) => (
          <div
            key={i}
            aria-hidden
            className="absolute border-2 border-primary bg-primary/10"
            style={{ left: pct(a.x), top: pct(a.y), width: pct(a.w), height: pct(a.h) }}
          >
            <span className="absolute -top-px start-0 bg-primary px-1 text-xs font-bold text-primary-foreground">{i + 1}</span>
          </div>
        ))}
        {drawing && (
          <div
            aria-hidden
            className="absolute border-2 border-dashed border-primary"
            style={{ left: pct(drawing.x), top: pct(drawing.y), width: pct(drawing.w), height: pct(drawing.h) }}
          />
        )}
      </div>

      {annotations.length > 0 && (
        <ol className="flex flex-col gap-2" aria-label={t('listLabel', { n })}>
          {annotations.map((a, i) => (
            <li key={i} className="flex items-start gap-2">
              <span className="mt-2 inline-flex size-6 shrink-0 items-center justify-center rounded-full bg-primary text-xs font-bold text-primary-foreground">
                {i + 1}
              </span>
              <label htmlFor={`${id}-note-${i}`} className="sr-only">
                {t('noteLabel', { i: i + 1 })}
              </label>
              <textarea
                id={`${id}-note-${i}`}
                ref={(el) => {
                  noteRefs.current[i] = el;
                }}
                rows={1}
                dir="auto"
                maxLength={MAX_NOTE_CHARS}
                className={fieldCls}
                placeholder={t('notePlaceholder')}
                value={a.note}
                onChange={(e) => onChange(annotations.map((x, j) => (j === i ? { ...x, note: e.target.value } : x)))}
              />
              <button
                type="button"
                className="mt-1 rounded-md border border-border p-1.5 hover:border-error"
                aria-label={t('remove', { i: i + 1 })}
                onClick={() => onChange(annotations.filter((_, j) => j !== i))}
              >
                <Trash2 aria-hidden className="size-4" />
              </button>
            </li>
          ))}
        </ol>
      )}

      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className={btn} disabled={full} onClick={() => add(DEFAULT_BOX)}>
          <Plus aria-hidden className="size-4" /> {t('add')}
        </button>
        <p className="text-xs text-muted" role="status">
          {full ? t('limit', { max: MAX_ANNOTATIONS }) : t('count', { count: annotations.length })}
        </p>
      </div>
      {annotations.some((a) => !a.note.trim()) && <p className="text-xs text-muted">{t('emptyNote')}</p>}
    </section>
  );
}
