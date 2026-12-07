'use client';
/**
 * PrivacyNotice — screens may show personal data; must be acknowledged before Analyze.
 * WBS 4.3.1. Owner: Member 4.
 */
import { ShieldAlert } from 'lucide-react';
import { useId } from 'react';
import { useTranslations } from 'next-intl';

export interface PrivacyNoticeProps {
  acknowledged: boolean;
  onChange(next: boolean): void;
  showError?: boolean;
}

export function PrivacyNotice({ acknowledged, onChange, showError }: PrivacyNoticeProps) {
  const t = useTranslations('wmw.input.privacy');
  const id = useId();
  return (
    <section
      aria-labelledby={`${id}-title`}
      className={`flex flex-col gap-2 rounded-xl border px-4 py-3 ${showError && !acknowledged ? 'border-error' : 'border-warning/50 bg-warning/5'}`}
    >
      <h3 id={`${id}-title`} className="flex items-center gap-2 text-sm font-semibold">
        <ShieldAlert aria-hidden className="size-4 text-warning" /> {t('title')}
      </h3>
      <ul className="list-disc ps-5 text-xs text-muted">
        <li>{t('point1')}</li>
        <li>{t('point2')}</li>
        <li>{t('point3')}</li>
      </ul>
      <label className="flex items-start gap-2 text-sm">
        <input
          type="checkbox"
          checked={acknowledged}
          onChange={(e) => onChange(e.target.checked)}
          className="mt-0.5 size-4 accent-primary"
          aria-invalid={(showError && !acknowledged) || undefined}
        />
        <span>{t('acknowledge')}</span>
      </label>
    </section>
  );
}
