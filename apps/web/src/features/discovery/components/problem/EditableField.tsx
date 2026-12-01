'use client';

import { useTranslations } from 'next-intl';
import { useState, type KeyboardEvent } from 'react';
import { inputClass, labelClass, primaryButtonClass, secondaryButtonClass } from '../shared/styles';
import { ListEditor } from './ListEditor';

export type EditableKind = 'text' | 'textarea' | 'list' | 'select';

export interface EditableFieldProps {
  id: string;
  label: string;
  kind: EditableKind;
  value: string | string[];
  options?: { value: string; label: string }[];
  disabled?: boolean;
  onSave: (value: string | string[]) => Promise<boolean>;
  onEditingChange?: (editing: boolean) => void;
}

export function EditableField({ id, label, kind, value, options, disabled, onSave, onEditingChange }: EditableFieldProps) {
  const t = useTranslations('discovery');
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<string | string[]>(value);
  const [saving, setSaving] = useState(false);

  function start() {
    setDraft(Array.isArray(value) ? [...value] : value);
    setEditing(true);
    onEditingChange?.(true);
  }

  function cancel() {
    setEditing(false);
    onEditingChange?.(false);
  }

  async function save() {
    setSaving(true);
    const ok = await onSave(draft);
    setSaving(false);
    if (ok) {
      setEditing(false);
      onEditingChange?.(false);
    }
  }

  function onKeyDown(event: KeyboardEvent) {
    if (event.key === 'Escape') {
      event.preventDefault();
      cancel();
    }
  }

  if (!editing) {
    const shown = kind === 'select' ? (options?.find((option) => option.value === value)?.label ?? String(value)) : value;
    const empty = Array.isArray(shown) ? shown.length === 0 : !shown || (kind === 'select' && value === 'unknown');
    return (
      <div className="flex items-start justify-between gap-3 rounded-md px-1 py-1.5" data-field={id}>
        <div className="min-w-0 flex-1">
          <p className={labelClass}>{label}</p>
          {empty ? (
            <p className="mt-0.5 text-sm italic text-muted-foreground">{t('common.notCaptured')}</p>
          ) : Array.isArray(shown) ? (
            <ul className="mt-0.5 list-disc ps-5 text-sm">
              {shown.map((item) => (
                <li key={item} dir="auto">
                  {item}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-0.5 whitespace-pre-wrap text-sm" dir="auto">
              {shown}
            </p>
          )}
        </div>
        <button
          type="button"
          className="rounded-md px-2 py-1 text-sm font-medium text-primary hover:bg-accent focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-50"
          onClick={start}
          disabled={disabled}
          aria-label={t('common.editLabel', { field: label })}
        >
          {t('common.edit')}
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2 rounded-md border border-primary/40 bg-accent/40 p-3" onKeyDown={onKeyDown} data-field={id}>
      {kind === 'list' ? (
        <ListEditor id={`${id}-new`} label={label} items={draft as string[]} onChange={setDraft} disabled={saving} />
      ) : (
        <>
          <label htmlFor={id} className={labelClass}>
            {label}
          </label>
          {kind === 'textarea' ? (
            <textarea id={id} rows={3} dir="auto" className={inputClass} value={draft as string} onChange={(event) => setDraft(event.target.value)} disabled={saving} autoFocus />
          ) : kind === 'select' ? (
            <select id={id} className={inputClass} value={draft as string} onChange={(event) => setDraft(event.target.value)} disabled={saving} autoFocus>
              {(options ?? []).map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          ) : (
            <input id={id} dir="auto" className={inputClass} value={draft as string} onChange={(event) => setDraft(event.target.value)} disabled={saving} autoFocus />
          )}
        </>
      )}
      <div className="flex gap-2">
        <button type="button" className={primaryButtonClass} onClick={save} disabled={saving}>
          {saving ? t('problem.saving') : t('common.save')}
        </button>
        <button type="button" className={secondaryButtonClass} onClick={cancel} disabled={saving}>
          {t('common.cancel')}
        </button>
      </div>
    </div>
  );
}
