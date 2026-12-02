'use client';
/**
 * TagInput — applications/tools used in the task (Outlook, Adobe Reader, Excel). Owner: M4.
 * Enter or comma (Latin or Arabic) adds a tag; Backspace on an empty field removes the last.
 */
import { useId, useState, type KeyboardEvent } from 'react';
import { useTranslations } from 'next-intl';

export interface TagInputProps {
  label: string;
  hint?: string;
  placeholder?: string;
  value: string[];
  onChange(next: string[]): void;
  max?: number;
  error?: string;
}

export function TagInput({ label, hint, placeholder, value, onChange, max = 12, error }: TagInputProps) {
  const t = useTranslations('wmw.new');
  const id = useId();
  const [draft, setDraft] = useState('');

  const add = (raw: string) => {
    const tag = raw.replace(/[,،]/g, ' ').trim().replace(/\s+/g, ' ');
    if (!tag || value.length >= max) return;
    if (value.some((v) => v.toLowerCase() === tag.toLowerCase())) return;
    onChange([...value, tag]);
  };

  const onKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' || e.key === ',' || e.key === '،') {
      e.preventDefault();
      add(draft);
      setDraft('');
    } else if (e.key === 'Backspace' && !draft && value.length) {
      onChange(value.slice(0, -1));
    }
  };

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-semibold">
        {label}
      </label>
      <div
        className={`flex min-h-10 flex-wrap items-center gap-1.5 rounded-lg border bg-background px-2 py-1.5 focus-within:ring-2 focus-within:ring-ring ${
          error ? 'border-destructive' : 'border-input'
        }`}
      >
        <ul className="contents" aria-label={label}>
          {value.map((tag) => (
            <li key={tag} className="flex items-center gap-1 rounded-full bg-accent px-2.5 py-0.5 text-sm text-accent-foreground">
              <span dir="auto">{tag}</span>
              <button
                type="button"
                className="rounded-full px-1 leading-none hover:bg-background/60 focus-visible:outline focus-visible:outline-2"
                aria-label={t('removeTag', { tag })}
                onClick={() => onChange(value.filter((v) => v !== tag))}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
        <input
          id={id}
          className="min-w-32 flex-1 bg-transparent px-1 py-1 text-sm outline-none"
          value={draft}
          placeholder={value.length ? undefined : placeholder}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={onKeyDown}
          onBlur={() => {
            add(draft);
            setDraft('');
          }}
          aria-invalid={error ? true : undefined}
          aria-describedby={`${id}-hint${error ? ` ${id}-err` : ''}`}
        />
      </div>
      {hint && (
        <small id={`${id}-hint`} className="text-xs text-muted-foreground">
          {hint}
        </small>
      )}
      {error && (
        <small id={`${id}-err`} className="text-xs text-destructive" role="alert">
          {error}
        </small>
      )}
    </div>
  );
}
