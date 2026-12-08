'use client';
/**
 * ScreenshotUploader — drop zone + file picker. PNG/JPEG/WebP only, ≤ 10 MB each, ≤ 20 images;
 * rejected files are listed with their reason. WBS 4.3.1. Owner: Member 4.
 */
import { Upload } from 'lucide-react';
import { useId, useState, type DragEvent } from 'react';
import { useTranslations } from 'next-intl';
import { IMAGE_TYPES, MAX_SCREENSHOTS, type Rejected } from '../../services/inputDraft';

export interface DropZoneProps {
  label: string;
  hint: string;
  accept: string;
  multiple?: boolean;
  disabled?: boolean;
  onFiles(files: File[]): void;
}

/** Shared drop zone (screenshots, video, supporting files). Keyboard: the label opens the picker. */
export function DropZone({ label, hint, accept, multiple, disabled, onFiles }: DropZoneProps) {
  const id = useId();
  const [over, setOver] = useState(false);
  const drop = (e: DragEvent) => {
    e.preventDefault();
    setOver(false);
    if (!disabled) onFiles(Array.from(e.dataTransfer.files));
  };
  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setOver(true);
      }}
      onDragLeave={() => setOver(false)}
      onDrop={drop}
      className={`flex flex-col items-center gap-1 rounded-lg border-2 border-dashed px-4 py-6 text-center ${
        over ? 'border-primary bg-primary/5' : 'border-border'
      } ${disabled ? 'opacity-60' : ''}`}
    >
      <Upload aria-hidden className="size-5 text-muted" />
      <label
        htmlFor={id}
        className="cursor-pointer text-sm font-semibold text-primary underline-offset-2 hover:underline focus-within:underline"
      >
        {label}
      </label>
      <input
        id={id}
        type="file"
        accept={accept}
        multiple={multiple}
        disabled={disabled}
        className="sr-only"
        onChange={(e) => {
          onFiles(Array.from(e.target.files ?? []));
          e.target.value = ''; // allow picking the same file again
        }}
      />
      <p className="text-xs text-muted">{hint}</p>
    </div>
  );
}

export function RejectedList({ items }: { items: Rejected[] }) {
  const t = useTranslations('wmw.input.rejected');
  if (!items.length) return null;
  return (
    <ul role="alert" className="flex flex-col gap-1 rounded-lg border bg-surface border-error px-3 py-2 text-xs text-error">
      {items.map((r, i) => (
        <li key={`${r.name}-${i}`}>
          <span dir="auto" className="font-semibold">
            {r.name}
          </span>
          : {t(r.reason)}
        </li>
      ))}
    </ul>
  );
}

export interface ScreenshotUploaderProps {
  count: number;
  rejected: Rejected[];
  onFiles(files: File[]): void;
}

export function ScreenshotUploader({ count, rejected, onFiles }: ScreenshotUploaderProps) {
  const t = useTranslations('wmw.input.screenshots');
  return (
    <div className="flex flex-col gap-2">
      <DropZone
        label={t('pick')}
        hint={t('limits', { count, max: MAX_SCREENSHOTS })}
        accept={IMAGE_TYPES.join(',')}
        multiple
        disabled={count >= MAX_SCREENSHOTS}
        onFiles={onFiles}
      />
      <RejectedList items={rejected} />
    </div>
  );
}
