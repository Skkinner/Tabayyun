'use client';
/**
 * ModeSelector — Text / Screenshots / Video toggles, any non-empty combination (C1–C7).
 * WBS 4.3.1. Owner: Member 4.
 */
import { FileText, Images, Video } from 'lucide-react';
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
      <div className="flex flex-wrap gap-2">
        {MODES.map((m) => {
          const Icon = ICONS[m];
          const on = value.includes(m);
          return (
            <button
              key={m}
              type="button"
              aria-pressed={on}
              onClick={() => toggle(m)}
              className={`flex items-center gap-2 rounded-lg border px-4 py-2 text-sm font-medium focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 ${
                on ? 'border-primary bg-primary/10 text-primary' : 'border-border hover:border-primary'
              }`}
            >
              <Icon aria-hidden className="size-4" />
              {t(`modes.${m}`)}
            </button>
          );
        })}
      </div>
    </fieldset>
  );
}
