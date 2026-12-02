'use client';
/**
 * VideoInput — one MP4/WebM ≤ 200 MB; native preview (always LTR); duration read from the
 * file's metadata. WBS 4.3.1. Owner: Member 4.
 */
import { Trash2, Video } from 'lucide-react';
import { useTranslations } from 'next-intl';
import { formatBytes, formatDuration, VIDEO_TYPES, type Rejected, type VideoDraft } from '../../services/inputDraft';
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

  return (
    <div className="flex flex-col gap-3">
      {value ? (
        <div className="flex flex-col gap-2 rounded-xl border border-border p-3">
          {value.previewUrl ? (
            <video
              dir="ltr"
              controls
              preload="metadata"
              src={value.previewUrl}
              aria-label={t('preview')}
              className="max-h-80 w-full rounded-lg bg-black"
              onLoadedMetadata={(e) => {
                const d = e.currentTarget.duration;
                if (Number.isFinite(d)) onDuration(d);
              }}
            />
          ) : (
            <div className="flex items-center gap-2 rounded-lg bg-muted/15 px-3 py-6 text-sm text-muted">
              <Video aria-hidden className="size-5" /> {t('stored')}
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
              {value.durationSec === null ? t('readingDuration') : t('duration', { time: formatDuration(value.durationSec) })}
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
