'use client';
/**
 * VideoInput — one MP4/WebM ≤ 200 MB; native preview (always LTR); duration read from the
 * file's metadata. If the browser can't play the codec, the duration is read from the MP4
 * header instead and the user is told the server will still analyze it. WBS 4.3.1. Owner: Member 4.
 */
import { Info, Trash2, Video } from 'lucide-react';
import { useTranslations } from 'next-intl';
import { useState } from 'react';
import {
  formatBytes,
  formatDuration,
  readMp4Duration,
  VIDEO_TYPES,
  type Rejected,
  type VideoDraft,
} from '../../services/inputDraft';
import { DropZone, RejectedList } from './ScreenshotUploader';

export interface VideoInputProps {
  value: VideoDraft | null;
  rejected: Rejected[];
  onFile(file: File): void;
  onDuration(sec: number): void;
  onRemove(): void;
}

export function VideoInput({ value, rejected, onFile, onDuration, onRemove }: VideoInputProps) {
  const t = useTranslations('wmw.input.video');
  // The preview URL this browser couldn't play (keyed by URL so a new file resets it).
  const [unplayable, setUnplayable] = useState<string | null>(null);
  const cantPlay = !!value?.previewUrl && unplayable === value.previewUrl;

  async function handleError() {
    if (!value?.previewUrl) return;
    setUnplayable(value.previewUrl);
    if (value.durationSec !== null) return;
    const sec = value.file ? await readMp4Duration(value.file) : null;
    // 0 = unknown: the server reads the real length when it extracts frames, so don't block.
    onDuration(sec ?? 0);
  }

  return (
    <div className="flex flex-col gap-3">
      {value ? (
        <div className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-3">
          {value.previewUrl && !cantPlay ? (
            <video
              dir="ltr"
              controls
              preload="metadata"
              src={value.previewUrl}
              aria-label={t('preview')}
              className="max-h-80 w-full rounded-lg bg-black"
              onLoadedMetadata={(e) => {
                const d = e.currentTarget.duration;
                // Recorded WebM often reports Infinity: 0 = unknown, the server reads the length.
                onDuration(Number.isFinite(d) ? d : 0);
              }}
              onError={() => void handleError()}
            />
          ) : (
            <div className="flex items-center gap-2 rounded-lg bg-muted/15 px-3 py-6 text-sm text-muted" role={cantPlay ? 'status' : undefined}>
              {cantPlay ? <Info aria-hidden className="size-5 shrink-0" /> : <Video aria-hidden className="size-5" />}
              {cantPlay ? t('noPreview') : t('stored')}
            </div>
          )}
          <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-sm">
            <span dir="auto" className="font-semibold">
              {value.fileName}
            </span>
            <span className="text-muted" dir="ltr">
              {formatBytes(value.sizeBytes)}
            </span>
            <span className="text-muted">
              {value.durationSec === null
                ? t('readingDuration')
                : value.durationSec > 0
                  ? t('duration', { time: formatDuration(value.durationSec) })
                  : t('durationUnknown')}
            </span>
            <button
              type="button"
              onClick={onRemove}
              className="ms-auto flex items-center gap-1 rounded-md border border-border px-2 py-1 text-xs hover:border-error"
            >
              <Trash2 aria-hidden className="size-3.5" /> {t('remove')}
            </button>
          </div>
        </div>
      ) : null}
      <DropZone
        label={value ? t('replace') : t('pick')}
        hint={t('limits')}
        accept={VIDEO_TYPES.join(',')}
        onFiles={(files) => files[0] && onFile(files[0])}
      />
      <RejectedList items={rejected} />
    </div>
  );
}
