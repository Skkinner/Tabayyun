'use client';
/**
 * ModeSelector — Text / Screenshots / Video toggles, any non-empty combination (C1–C7).
 * WBS 4.3.1. Owner: Member 4.
 */
import { Check, FileText, Images, Video } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { InputMode } from '@/contracts/watch-me-work';
import { MODES } from '../../services/inputDraft';

export interface ModeSelectorProps {
  value: InputMode[];
  onChange(next: InputMode[]): void;
}

const ICONS = { text: FileText, screenshots: Images, video: Video } as const;

export function ModeSelector({ value, onChange }: ModeSelectorProps) {
  const t = useTranslations('wmw.input');
  const toggle = (m: InputMode) =>
    onChange(value.includes(m) ? value.filter((x) => x !== m) : MODES.filter((x) => x === m || value.includes(x)));

  return (
    <fieldset className="flex flex-col gap-2">
      <legend className="text-sm font-semibold">{t('modes.legend')}</legend>
      <p className="text-xs text-muted">{t('modes.hint')}</p>
      <div className="grid grid-cols-1 gap-3 tablet:max-w-xl tablet:grid-cols-3">
        {MODES.map((m) => {
          const Icon = ICONS[m];
          const on = value.includes(m);
          return (
            <button
              key={m}
              type="button"
              aria-pressed={on}
              onClick={() => toggle(m)}
              className={`relative flex items-center gap-3 rounded-lg border bg-surface p-3 text-start text-sm font-semibold transition-[border-color,box-shadow,transform] duration-150 active:scale-[0.98] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 ${
                on ? 'border-primary ring-2 ring-primary' : 'border-border hover:border-muted/50'
              }`}
            >
              <span
                aria-hidden
                className={`flex size-9 shrink-0 items-center justify-center rounded-md ${on ? 'bg-primary text-primary-foreground' : 'bg-text/5 text-text'}`}
              >
                <Icon className="size-4" />
              </span>
              {t(`modes.${m}`)}
              {on && <Check aria-hidden className="ms-auto size-4 text-primary" />}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
