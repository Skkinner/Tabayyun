'use client';
/**
 * InputSummary — enabled modes, what each contains, the combination (C1–C7) and why Analyze
 * is still disabled. WBS 4.3.1. Owner: Member 4.
 */
import { useTranslations } from 'next-intl';
import {
  analyzeBlockers,
  combinationOf,
  formatDuration,
  modeState,
  MODES,
  type InputDraft,
  type ModeState,
} from '../../services/inputDraft';

export interface InputSummaryProps {
  draft: InputDraft;
}

const DOT: Record<ModeState, string> = {
  off: 'bg-muted/30',
  empty: 'bg-error',
  tooShort: 'bg-warning',
  ready: 'bg-success',
};

export function InputSummary({ draft }: InputSummaryProps) {
  const t = useTranslations('wmw.input.summary');
  const combo = combinationOf(draft.modes);
  const blockers = analyzeBlockers(draft);

  const detail = (m: (typeof MODES)[number]) => {
    if (m === 'text') return t('textDetail', { count: draft.text.description.trim().length });
    if (m === 'screenshots') return t('screenshotsDetail', { count: draft.screenshots.length });
    return draft.video
      ? t('videoDetail', { time: draft.video.durationSec === null ? '–' : formatDuration(draft.video.durationSec) })
      : t('videoNone');
  };

  return (
    <section aria-labelledby="wmw-input-summary" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <h3 id="wmw-input-summary" className="text-sm font-semibold">
        {t('title')} {combo && <span className="ms-1 rounded-full bg-muted/15 px-2 py-0.5 text-xs" dir="ltr">{combo}</span>}
      </h3>
      <ul className="flex flex-col gap-1.5 text-sm">
        {MODES.map((m) => {
          const s = modeState(draft, m);
          return (
            <li key={m} className="flex items-center gap-2">
              <span aria-hidden className={`size-2 rounded-full ${DOT[s]}`} />
              <span className="font-medium">{t(`mode.${m}`)}</span>
              <span className="text-muted">— {s === 'off' ? t('off') : detail(m)}</span>
              <span className="sr-only">{t(`state.${s}`)}</span>
            </li>
          );
        })}
        {draft.supporting.length > 0 && (
          <li className="text-muted">{t('supportingDetail', { count: draft.supporting.length })}</li>
        )}
      </ul>
      {blockers.length > 0 ? (
        <div>
          <p className="text-xs font-semibold">{t('blockedTitle')}</p>
          <ul className="list-disc ps-5 text-xs text-muted" data-testid="analyze-blockers">
            {blockers.map((b) => (
              <li key={b}>{t(`blocked.${b}`)}</li>
            ))}
          </ul>
        </div>
      ) : (
        <p className="text-xs text-success">{t('ready')}</p>
      )}
    </section>
  );
}
