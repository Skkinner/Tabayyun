'use client';
/**
 * SupportingFiles — up to 5 sample files (PDF, Excel, CSV, Word, text) used later to test the
 * generated script. WBS 4.3.1. Owner: Member 4.
 */
import { Paperclip, Trash2 } from 'lucide-react';
import { useTranslations } from 'next-intl';
import { formatBytes, MAX_SUPPORTING_FILES, SUPPORTING_KINDS, type Rejected, type SupportingDraft } from '../../services/inputDraft';
import { DropZone, RejectedList } from './ScreenshotUploader';

export interface SupportingFilesProps {
  items: SupportingDraft[];
  rejected: Rejected[];
  onFiles(files: File[]): void;
  onRemove(key: string): void;
}

export function SupportingFiles({ items, rejected, onFiles, onRemove }: SupportingFilesProps) {
  const t = useTranslations('wmw.input.supporting');
  return (
    <div className="flex flex-col gap-2">
      {items.length > 0 && (
        <ul className="flex flex-col gap-1">
          {items.map((f) => (
            <li key={f.key} className="flex items-center gap-2 rounded-lg border bg-surface border-border px-3 py-1.5 text-sm">
              <Paperclip aria-hidden className="size-4 text-muted" />
              <span dir="auto" className="truncate">
                {f.name}
              </span>
              <span className="text-xs text-muted" dir="ltr">
                {formatBytes(f.sizeBytes)}
              </span>
              <button
                type="button"
                onClick={() => onRemove(f.key)}
                aria-label={t('remove', { name: f.name })}
                className="ms-auto rounded-md p-1 hover:text-error"
              >
                <Trash2 aria-hidden className="size-4" />
              </button>
            </li>
          ))}
        </ul>
      )}
      <DropZone
        label={t('pick')}
        hint={t('limits', { max: MAX_SUPPORTING_FILES })}
        accept={SUPPORTING_KINDS.map((k) => `.${k}`).join(',')}
        multiple
        disabled={items.length >= MAX_SUPPORTING_FILES}
        onFiles={onFiles}
      />
      <RejectedList items={rejected} />
    </div>
  );
}
