'use client';

import { useTranslations } from 'next-intl';
import type { Locale } from '@/contracts/common';

export interface ReportLangToggleProps {
  value: Locale;
  onChange: (value: Locale) => void;
  disabled?: boolean;
}

const OPTIONS: Locale[] = ['en', 'ar'];

export function ReportLangToggle({ value, onChange, disabled }: ReportLangToggleProps) {
  const t = useTranslations('discovery.report');
  return (
    <div role="radiogroup" aria-label={t('language')} className="inline-flex items-center gap-1 rounded-lg border border-border bg-surface p-1">
      <span className="px-2 text-xs font-medium text-muted">{t('language')}</span>
      {OPTIONS.map((option) => (
        <button
          key={option}
          type="button"
          role="radio"
          lang={option}
          aria-checked={value === option}
          disabled={disabled}
          onClick={() => onChange(option)}
          className={`rounded-md px-3 py-1 text-xs font-medium transition focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-50 ${
            value === option ? 'bg-primary text-primary-foreground' : 'text-text hover:bg-accent'
          }`}
        >
          {option === 'en' ? t('languageEn') : t('languageAr')}
        </button>
      ))}
    </div>
  );
}
