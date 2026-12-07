'use client';
/**
 * InputStudio — P14 body: mode toggles, text, screenshots, video, supporting files, privacy,
 * summary and the Analyze button. WBS 4.3.1. Owner: Member 4.
 *
 * Holds the InputDraft in state; every file operation goes through services/inputDraft so
 * object URLs are revoked on remove/replace and on unmount. Presentational about saving:
 * `onSubmit(draft)` is called only when the Analyze rules pass.
 */
import { useEffect, useId, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { useTranslations } from 'next-intl';
import type { InputMode } from '@/contracts/watch-me-work';
import {
  addScreenshots,
  addSupporting,
  analyzeBlockers,
  browserUrls,
  clearVideo,
  DEMO_B_TEXT,
  EMPTY_DRAFT,
  moveScreenshot,
  removeScreenshot,
  replaceScreenshot,
  revokeAll,
  setVideo,
  type InputDraft,
  type Rejected,
  type UrlApi,
} from '../../services/inputDraft';
import { InputSummary } from './InputSummary';
import { ModeSelector } from './ModeSelector';
import { PrivacyNotice } from './PrivacyNotice';
import { AnnotationLayer } from './AnnotationLayer';
import { ScreenshotGallery } from './ScreenshotGallery';
import { ScreenshotUploader } from './ScreenshotUploader';
import { SupportingFiles } from './SupportingFiles';
import { fieldCls, TextDescriptionInput } from './TextDescriptionInput';
import { VideoInput } from './VideoInput';

export interface InputStudioProps {
  initial?: InputDraft;
  submitting?: boolean;
  /** Already translated message shown above the button when saving failed. */
  submitError?: string | null;
  onSubmit(draft: InputDraft): void;
  /** Injected in tests to observe object URL creation / revocation. */
  urls?: UrlApi;
}

function Section({ title, hint, children }: { title: string; hint?: string; children: ReactNode }) {
  const id = useId();
  return (
    <section aria-labelledby={id} className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <header>
        <h2 id={id} className="text-base font-semibold">
          {title}
        </h2>
        {hint && <p className="text-xs text-muted">{hint}</p>}
      </header>
      {children}
    </section>
  );
}

export function InputStudio({ initial, submitting = false, submitError, onSubmit, urls = browserUrls }: InputStudioProps) {
  const t = useTranslations('wmw.input');
  const id = useId();
  const [draft, setDraft] = useState<InputDraft>(initial ?? EMPTY_DRAFT);
  const [tried, setTried] = useState(false);
  const [shotRejected, setShotRejected] = useState<Rejected[]>([]);
  const [videoRejected, setVideoRejected] = useState<Rejected[]>([]);
  const [supportRejected, setSupportRejected] = useState<Rejected[]>([]);
  const [annotating, setAnnotating] = useState<string | null>(null);
  const annotatedShot = draft.screenshots.find((s) => s.key === annotating) ?? null;

  // Revoke every preview URL still alive when the studio unmounts.
  const latest = useRef(draft);
  latest.current = draft;
  useEffect(() => () => revokeAll(latest.current, urls), [urls]);

  const patch = (p: Partial<InputDraft>) => setDraft((d) => ({ ...d, ...p }));
  const on = (m: InputMode) => draft.modes.includes(m);
  const blockers = analyzeBlockers(draft);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    setTried(true);
    if (blockers.length === 0 && !submitting) onSubmit(draft);
  };

  return (
    <form noValidate onSubmit={submit} className="flex flex-col gap-5" aria-busy={submitting || undefined}>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <ModeSelector value={draft.modes} onChange={(modes) => patch({ modes })} />
        <button
          type="button"
          onClick={() => patch({ modes: Array.from(new Set<InputMode>([...draft.modes, 'text'])), text: DEMO_B_TEXT })}
          className="rounded-lg border bg-surface border-border px-3 py-1.5 text-xs font-medium hover:border-primary"
        >
          {t('prefill')}
        </button>
      </div>

      <div className="grid gap-5 laptop:grid-cols-[minmax(0,1fr)_20rem]">
        <div className="flex flex-col gap-5">
          {on('text') && (
            <Section title={t('text.title')} hint={t('text.hint')}>
              <TextDescriptionInput value={draft.text} onChange={(text) => patch({ text })} showErrors={tried} />
            </Section>
          )}

          {on('screenshots') && (
            <Section title={t('screenshots.title')} hint={t('screenshots.hint')}>
              <ScreenshotUploader
                count={draft.screenshots.length}
                rejected={shotRejected}
                onFiles={(files) => {
                  const r = addScreenshots(draft.screenshots, files, urls);
                  patch({ screenshots: r.screenshots });
                  setShotRejected(r.rejected);
                }}
              />
              <ScreenshotGallery
                items={draft.screenshots}
                onMove={(key, delta) => patch({ screenshots: moveScreenshot(draft.screenshots, key, delta) })}
                onRemove={(key) => patch({ screenshots: removeScreenshot(draft.screenshots, key, urls) })}
                onReplace={(key, file) => {
                  const r = replaceScreenshot(draft.screenshots, key, file, urls);
                  patch({ screenshots: r.screenshots });
                  setShotRejected(r.rejected ? [r.rejected] : []);
                }}
                onDescribe={(key, description) =>
                  patch({ screenshots: draft.screenshots.map((s) => (s.key === key ? { ...s, description } : s)) })
                }
                annotating={annotating}
                onAnnotate={(key) => setAnnotating((k) => (k === key ? null : key))}
              />
              {annotatedShot?.previewUrl && (
                <AnnotationLayer
                  n={draft.screenshots.indexOf(annotatedShot) + 1}
                  imageUrl={annotatedShot.previewUrl}
                  annotations={annotatedShot.annotations ?? []}
                  onChange={(annotations) =>
                    patch({ screenshots: draft.screenshots.map((s) => (s.key === annotatedShot.key ? { ...s, annotations } : s)) })
                  }
                  onClose={() => setAnnotating(null)}
                />
              )}
              <div className="flex flex-col gap-1.5">
                <label htmlFor={`${id}-overall`} className="text-sm font-semibold">
                  {t('screenshots.overall')}
                </label>
                <textarea
                  id={`${id}-overall`}
                  rows={2}
                  dir="auto"
                  maxLength={4000}
                  className={fieldCls}
                  placeholder={t('screenshots.overallPlaceholder')}
                  value={draft.overallDescription}
                  onChange={(e) => patch({ overallDescription: e.target.value })}
                />
              </div>
            </Section>
          )}

          {on('video') && (
            <Section title={t('video.title')} hint={t('video.hint')}>
              <VideoInput
                value={draft.video}
                rejected={videoRejected}
                onFile={(file) => {
                  const r = setVideo(draft.video, file, urls);
                  patch({ video: r.video });
                  setVideoRejected(r.rejected ? [r.rejected] : []);
                }}
                onDuration={(sec) => setDraft((d) => (d.video ? { ...d, video: { ...d.video, durationSec: sec } } : d))}
                onRemove={() => patch({ video: clearVideo(draft.video, urls) })}
              />
            </Section>
          )}

          <Section title={t('frequency.title')} hint={t('frequency.hint')}>
            <div className="grid gap-4 tablet:grid-cols-2">
              <div className="flex flex-col gap-1.5">
                <label htmlFor={`${id}-freq`} className="text-sm font-semibold">
                  {t('frequency.perDay')}
                </label>
                <input
                  id={`${id}-freq`}
                  inputMode="numeric"
                  className={fieldCls}
                  value={draft.frequencyPerDay}
                  onChange={(e) => patch({ frequencyPerDay: e.target.value })}
                  aria-invalid={blockers.includes('frequency') || undefined}
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <label htmlFor={`${id}-secs`} className="text-sm font-semibold">
                  {t('frequency.secondsPerRun')}
                </label>
                <input
                  id={`${id}-secs`}
                  inputMode="decimal"
                  className={fieldCls}
                  value={draft.manualSecondsPerRun}
                  onChange={(e) => patch({ manualSecondsPerRun: e.target.value })}
                  aria-invalid={blockers.includes('duration') || undefined}
                />
              </div>
            </div>
          </Section>

          <Section title={t('supporting.title')} hint={t('supporting.hint')}>
            <SupportingFiles
              items={draft.supporting}
              rejected={supportRejected}
              onFiles={(files) => {
                const r = addSupporting(draft.supporting, files);
                patch({ supporting: r.supporting });
                setSupportRejected(r.rejected);
              }}
              onRemove={(key) => patch({ supporting: draft.supporting.filter((f) => f.key !== key) })}
            />
          </Section>
        </div>

        <aside className="flex flex-col gap-4 laptop:sticky laptop:top-4 laptop:self-start">
          <InputSummary draft={draft} />
          <PrivacyNotice
            acknowledged={draft.privacyAcknowledged}
            onChange={(privacyAcknowledged) => patch({ privacyAcknowledged })}
            showError={tried}
          />
          {submitError && (
            <p role="alert" className="text-sm text-error">
              {submitError}
            </p>
          )}
          <button
            type="submit"
            disabled={blockers.length > 0 || submitting}
            className="rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2"
          >
            {submitting ? t('saving') : t('analyze')}
          </button>
        </aside>
      </div>
    </form>
  );
}
