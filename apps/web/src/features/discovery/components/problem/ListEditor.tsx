'use client';

import { useTranslations } from 'next-intl';
import { useState, type KeyboardEvent } from 'react';
import { inputClass, secondaryButtonClass } from '../shared/styles';

export interface ListEditorProps {
  id: string;
  label: string;
  items: string[];
  onChange: (items: string[]) => void;
  disabled?: boolean;
}

export function ListEditor({ id, label, items, onChange, disabled }: ListEditorProps) {
  const t = useTranslations('discovery.problem');
  const [draft, setDraft] = useState('');

  function add() {
    const value = draft.trim();
    if (!value || items.includes(value)) return;
    onChange([...items, value]);
    setDraft('');
  }

  function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key === 'Enter') {
      event.preventDefault();
      add();
    }
  }

  return (
    <fieldset className="flex flex-col gap-2" disabled={disabled}>
      <legend className="mb-1 text-sm font-semibold">{label}</legend>
      <ul className="flex flex-col gap-1.5">
        {items.map((item, index) => (
          <li key={`${item}-${index}`} className="flex items-center gap-2">
            <input
              aria-label={`${label} ${index + 1}`}
              className={inputClass}
              dir="auto"
              value={item}
              onChange={(event) => onChange(items.map((current, position) => (position === index ? event.target.value : current)))}
            />
            <button
              type="button"
              className="rounded-md px-2 py-1 text-lg leading-none text-muted-foreground hover:bg-muted hover:text-destructive"
              aria-label={t('removeItem', { item })}
              onClick={() => onChange(items.filter((_, position) => position !== index))}
            >
              ×
            </button>
          </li>
        ))}
      </ul>
      <div className="flex items-center gap-2">
        <input
          id={id}
          aria-label={`${label}: ${t('addPlaceholder')}`}
          className={inputClass}
          dir="auto"
          placeholder={t('addPlaceholder')}
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          onKeyDown={onKeyDown}
        />
        <button type="button" className={secondaryButtonClass} onClick={add} disabled={!draft.trim()}>
          {t('addItem')}
        </button>
      </div>
    </fieldset>
  );
}
