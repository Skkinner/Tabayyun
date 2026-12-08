'use client';
/**
 * VideoTimeline — one iteration of the routine as a time bar (each step sized by its seconds)
 * plus the detected repetition (×11 · 27.5 s each). Click a step to select it. Time runs left
 * to right in both languages, like the video it comes from. WBS 4.4.3. Owner: Member 4.
 */
import { Repeat } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { WorkflowStep } from '@/contracts/watch-me-work';
import type { AnalysisResult } from '../../services/wmw.service';
import { clock } from '../../services/stepsEdit';

export interface VideoTimelineProps {
  steps: WorkflowStep[];
  repetition?: AnalysisResult['repetitions'][number];
  recordingSec?: number;
  selectedId: string | null;
  onSelect(id: string): void;
}

const COLORS = ['bg-copper/30', 'bg-accent', 'bg-copper/15', 'bg-text/10', 'bg-copper/45', 'bg-text/5'];

function videoTime(s: WorkflowStep): { start?: number; end?: number } {
  const ev = s.evidence.find((e) => e.source === 'video' && e.startSec != null);
  return { start: ev?.startSec, end: ev?.endSec };
}

export function VideoTimeline({ steps, repetition, recordingSec, selectedId, onSelect }: VideoTimelineProps) {
  const t = useTranslations('wmw.analysis.timeline');
  const loop = repetition ? steps.filter((s) => repetition.stepIds.includes(s.id)) : [];
  const shown = loop.length ? loop : steps;
  const seconds = shown.map((s) => {
    const { start, end } = videoTime(s);
    return start != null && end != null ? end - start : (s.estimatedSeconds ?? 0);
  });
  const total = seconds.reduce((a, b) => a + b, 0);
  if (!shown.length || total <= 0) return null;

  return (
    <section aria-labelledby="wmw-timeline-title" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="wmw-timeline-title" className="font-semibold">
          {repetition ? t('loopTitle') : t('title')}
        </h2>
        {repetition && (
          <p className="flex items-center gap-1.5 rounded-full bg-accent px-3 py-1 text-sm font-semibold text-accent-foreground">
            <Repeat aria-hidden className="size-4" />
            {t('repeats', { count: repetition.repeatCount })}
            {repetition.secondsPerRepetition != null && <> · {t('perRepetition', { sec: repetition.secondsPerRepetition })}</>}
          </p>
        )}
      </div>

      <ol dir="ltr" className="flex h-14 w-full overflow-hidden rounded-lg border bg-surface border-border" aria-label={t('barLabel')}>
        {shown.map((s, i) => {
          const sec = seconds[i] ?? 0;
          const { start } = videoTime(s);
          const active = s.id === selectedId;
          return (
            <li key={s.id} style={{ flexGrow: Math.max(sec, 0.5), flexBasis: 0 }} className="min-w-0">
              <button
                type="button"
                onClick={() => onSelect(s.id)}
                aria-pressed={active}
                title={`${s.order}. ${s.description}`}
                className={`flex h-full w-full flex-col items-start justify-center overflow-hidden border-e border-background px-1.5 text-start text-xs ${
                  COLORS[i % COLORS.length]
                } ${active ? 'ring-2 ring-inset ring-text' : 'hover:brightness-110'}`}
              >
                <span className="font-semibold">{s.order}</span>
                <span className="truncate">{start != null ? clock(start) : `${sec}s`}</span>
              </button>
            </li>
          );
        })}
      </ol>

      {repetition && recordingSec ? (
        <div dir="ltr" className="flex flex-col gap-1">
          <div className="relative h-2 rounded-full bg-muted/20" aria-hidden>
            {Array.from({ length: repetition.repeatCount }, (_, k) => {
              const per = repetition.secondsPerRepetition ?? total;
              return (
                <span
                  key={k}
                  className="absolute top-0 h-2 rounded-full bg-primary/60"
                  style={{
                    left: `${Math.min(100, ((k * per) / recordingSec) * 100)}%`,
                    width: `${Math.max(0.5, (per / recordingSec) * 100 - 0.4)}%`,
                  }}
                />
              );
            })}
          </div>
          <p className="flex justify-between text-xs text-muted">
            <span>00:00</span>
            <span>{t('recording', { time: clock(recordingSec) })}</span>
          </p>
        </div>
      ) : null}
    </section>
  );
}
