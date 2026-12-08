'use client';
/**
 * ScreenshotGallery — ordered thumbnails with index badge, move up/down, remove, replace and a
 * description per screenshot. Order follows reading direction (right-to-left in Arabic).
 * WBS 4.3.1. Owner: Member 4. Object URLs are revoked by the draft helpers on remove/replace.
 */
import { ArrowDown, ArrowUp, ImageIcon, Replace, SquareDashedMousePointer, Trash2 } from 'lucide-react';
import { useId } from 'react';
import { useTranslations } from 'next-intl';
import { formatBytes, IMAGE_TYPES, type ShotDraft } from '../../services/inputDraft';
import { fieldCls } from './TextDescriptionInput';

export interface ScreenshotGalleryProps {
  items: ShotDraft[];
  onMove(key: string, delta: -1 | 1): void;
  onRemove(key: string): void;
  onReplace(key: string, file: File): void;
  onDescribe(key: string, description: string): void;
  /** Open the annotation layer for this screenshot (WBS 4.8.1). */
  onAnnotate?(key: string): void;
  /** Key of the screenshot being annotated, if any. */
  annotating?: string | null;
}

const iconBtn =
  'rounded-md border border-border p-1.5 hover:border-primary disabled:opacity-40 focus-visible:outline focus-visible:outline-2';

export function ScreenshotGallery({ items, onMove, onRemove, onReplace, onDescribe, onAnnotate, annotating }: ScreenshotGalleryProps) {
  const t = useTranslations('wmw.input.screenshots');
  const id = useId();
  if (!items.length) return <p className="text-sm text-muted">{t('empty')}</p>;

  return (
    <ol className="grid gap-3 tablet:grid-cols-2 desktop:grid-cols-3" aria-label={t('galleryLabel')}>
      {items.map((s, i) => {
        const n = i + 1;
        return (
          <li key={s.key} className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-2">
            <div className="relative flex h-40 items-center justify-center overflow-hidden rounded-lg bg-muted/15">
              {s.previewUrl ? (
                // eslint-disable-next-line @next/next/no-img-element -- local object URL preview
                <img src={s.previewUrl} alt={s.description || t('alt', { n })} className="h-full w-full object-contain" />
              ) : (
                <ImageIcon aria-label={t('stored')} className="size-8 text-muted" />
              )}
              <span className="absolute start-2 top-2 rounded-full bg-primary px-2 py-0.5 text-xs font-bold text-primary-foreground">
                {n}
              </span>
            </div>
            <p className="truncate text-xs text-muted" dir="auto" title={s.fileName}>
              {s.fileName} · <span dir="ltr">{formatBytes(s.sizeBytes)}</span>
            </p>
            <label htmlFor={`${id}-${s.key}`} className="sr-only">
              {t('describe', { n })}
            </label>
            <textarea
              id={`${id}-${s.key}`}
              rows={2}
              dir="auto"
              maxLength={1000}
              className={fieldCls}
              placeholder={t('describePlaceholder')}
              value={s.description}
              onChange={(e) => onDescribe(s.key, e.target.value)}
            />
            <div className="flex items-center gap-1">
              <button type="button" className={iconBtn} disabled={i === 0} onClick={() => onMove(s.key, -1)} aria-label={t('moveEarlier', { n })}>
                <ArrowUp aria-hidden className="size-4" />
              </button>
              <button
                type="button"
                className={iconBtn}
                disabled={i === items.length - 1}
                onClick={() => onMove(s.key, 1)}
                aria-label={t('moveLater', { n })}
              >
                <ArrowDown aria-hidden className="size-4" />
              </button>
              {onAnnotate && (
                <button
                  type="button"
                  className={`${iconBtn} flex items-center gap-1 text-xs`}
                  disabled={!s.previewUrl}
                  aria-pressed={annotating === s.key}
                  title={s.previewUrl ? undefined : t('annotateNeedsImage')}
                  onClick={() => onAnnotate(s.key)}
                  aria-label={t('annotate', { n })}
                >
                  <SquareDashedMousePointer aria-hidden className="size-4" />
                  {(s.annotations?.length ?? 0) > 0 && <span aria-hidden>{s.annotations?.length}</span>}
                </button>
              )}
              <label className={`${iconBtn} ms-auto cursor-pointer`} title={t('replace', { n })}>
                <Replace aria-hidden className="size-4" />
                <span className="sr-only">{t('replace', { n })}</span>
                <input
                  type="file"
                  accept={IMAGE_TYPES.join(',')}
                  className="sr-only"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) onReplace(s.key, f);
                    e.target.value = '';
                  }}
                />
              </label>
              <button type="button" className={iconBtn} onClick={() => onRemove(s.key)} aria-label={t('remove', { n })}>
                <Trash2 aria-hidden className="size-4" />
              </button>
            </div>
          </li>
        );
      })}
    </ol>
  );
}
