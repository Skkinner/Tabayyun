'use client';
/**
 * KeyframeStrip — the recording's key moments (≤ 30, one loop when there is one) as thumbnails
 * with timestamps. Choosing one seeks the player and selects the step it belongs to. Thumbnails
 * are kept on the server after the recording is deleted. WBS 4.4.3. Owner: Member 4.
 */
import { useTranslations } from 'next-intl';
import type { Keyframe } from '../../services/wmw.service';
import { clock } from '../../services/stepsEdit';

export interface KeyframeStripProps {
  keyframes: Keyframe[];
  urlFor(index: number): string | null;
  /** Start of the selected step in the recording, to mark the key moment it falls in. */
  activeSec: number | null;
  onSelect(keyframe: Keyframe): void;
}

/** The key moment that contains ``sec`` (or the last one starting before it). */
export function keyframeAt(keyframes: Keyframe[], sec: number | null): Keyframe | null {
  if (sec == null) return null;
  return keyframes.filter((k) => k.startSec <= sec + 0.01).at(-1) ?? null;
}

export function KeyframeStrip({ keyframes, urlFor, activeSec, onSelect }: KeyframeStripProps) {
  const t = useTranslations('wmw.analysis.keyframes');
  if (!keyframes.length) return null;
  const active = keyframeAt(keyframes, activeSec);

  return (
    <section aria-labelledby="wmw-keyframes" className="flex flex-col gap-2">
      <h3 id="wmw-keyframes" className="text-sm font-semibold">
        {t('title', { count: keyframes.length })}
      </h3>
      <ol className="flex gap-2 overflow-x-auto pb-2">
        {keyframes.map((k) => {
          const url = urlFor(k.index);
          const time = clock(k.startSec);
          return (
            <li key={k.index} className="shrink-0">
              <button
                type="button"
                aria-pressed={active?.index === k.index}
                aria-label={t('moment', { time })}
                onClick={() => onSelect(k)}
                className={`flex w-32 flex-col gap-1 rounded-lg border p-1 text-start text-xs ${
                  active?.index === k.index ? 'border-primary ring-2 ring-primary/40' : 'border-border hover:border-primary'
                }`}
              >
                {url ? (
                  // Small server thumbnails (≤ 320 px), not worth next/image optimisation.
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={url} alt="" loading="lazy" className="aspect-video w-full rounded object-cover" />
                ) : (
                  <span aria-hidden className="flex aspect-video w-full items-center justify-center rounded bg-muted/20 text-muted">
                    {time}
                  </span>
                )}
                <span dir="ltr" className="self-start font-mono text-muted">
                  {time}
                </span>
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
