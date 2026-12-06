'use client';
/**
 * ScreenshotSequence — the uploaded screenshots in step order, with a flag between two of them
 * for every step the analysis inferred there (nothing on screen shows it, so the user must
 * confirm it). Choosing a screenshot or a flag selects its step. WBS 4.4.3. Owner: Member 4.
 */
import { AlertTriangle } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { Screenshot, WorkflowStep } from '@/contracts/watch-me-work';

export interface ScreenshotSequenceProps {
  screenshots: Screenshot[];
  steps: WorkflowStep[];
  urlFor(id: string): string | null;
  selectedId: string | null;
  onSelect(stepId: string): void;
}

const shotRefs = (s: WorkflowStep) =>
  s.evidence.filter((e) => e.source === 'screenshots' && e.ref !== 'inferred').map((e) => e.ref);

/**
 * Steps citing each screenshot, and the inferred steps that come after it (before the next
 * screenshot is cited). Inferred steps before the first screenshot are listed under index -1.
 */
export function sequence(screenshots: Screenshot[], steps: WorkflowStep[]) {
  const order = [...screenshots].sort((a, b) => a.order - b.order);
  const pos = new Map(order.map((s, i) => [s.id, i]));
  const cited = order.map(() => [] as WorkflowStep[]);
  const inferredAfter = new Map<number, WorkflowStep[]>();
  let current = -1;
  for (const step of [...steps].sort((a, b) => a.order - b.order)) {
    const idx = shotRefs(step).map((r) => pos.get(r)).filter((i): i is number => i != null);
    if (idx.length) {
      for (const i of idx) cited[i]!.push(step);
      current = Math.max(current, ...idx);
    } else if (step.certainty === 'inferred') {
      inferredAfter.set(current, [...(inferredAfter.get(current) ?? []), step]);
    }
  }
  return { order, cited, inferredAfter };
}

export function ScreenshotSequence({ screenshots, steps, urlFor, selectedId, onSelect }: ScreenshotSequenceProps) {
  const t = useTranslations('wmw.analysis.sequence');
  if (!screenshots.length) return null;
  const { order, cited, inferredAfter } = sequence(screenshots, steps);

  const Flags = ({ after }: { after: number }) =>
    (inferredAfter.get(after) ?? []).map((s) => (
      <li key={s.id} className="flex shrink-0 items-center">
        <button
          type="button"
          aria-pressed={selectedId === s.id}
          onClick={() => onSelect(s.id)}
          className={`flex max-w-40 items-start gap-1 rounded-lg border border-dashed px-2 py-1 text-start text-xs text-warning ${
            selectedId === s.id ? 'border-primary' : 'border-warning'
          }`}
        >
          <AlertTriangle aria-hidden className="mt-0.5 size-3.5 shrink-0" />
          <span>
            <span className="font-semibold">{t('inferred', { n: s.order })}</span>{' '}
            <span dir="auto">{s.description}</span>
          </span>
        </button>
      </li>
    ));

  return (
    <section aria-labelledby="wmw-sequence" className="flex flex-col gap-2">
      <h3 id="wmw-sequence" className="text-sm font-semibold">
        {t('title', { count: order.length })}
      </h3>
      <ol className="flex items-stretch gap-2 overflow-x-auto pb-2">
        <Flags after={-1} />
        {order.map((shot, i) => {
          const url = urlFor(shot.id);
          const first = cited[i]![0];
          const selected = cited[i]!.some((s) => s.id === selectedId);
          const label = t('shot', { n: i + 1, steps: cited[i]!.map((s) => s.order).join(', ') || '—' });
          return [
            <li key={shot.id} className="shrink-0">
              <button
                type="button"
                aria-pressed={selected}
                aria-label={label}
                disabled={!first}
                onClick={() => first && onSelect(first.id)}
                className={`flex w-36 flex-col gap-1 rounded-lg border p-1 text-start text-xs disabled:cursor-default ${
                  selected ? 'border-primary ring-2 ring-primary/40' : 'border-border enabled:hover:border-primary'
                }`}
              >
                {url ? (
                  // Uploaded screenshots served by the API; not worth next/image optimisation.
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={url} alt="" loading="lazy" className="aspect-video w-full rounded object-cover" />
                ) : (
                  <span aria-hidden className="flex aspect-video w-full items-center justify-center rounded bg-muted/20 text-muted">
                    {i + 1}
                  </span>
                )}
                <span className="font-semibold">{label}</span>
                {shot.description && (
                  <span dir="auto" className="line-clamp-2 text-muted">
                    {shot.description}
                  </span>
                )}
              </button>
            </li>,
            <Flags key={`f${i}`} after={i} />,
          ];
        })}
      </ol>
    </section>
  );
}
