'use client';
/** DemoPrefill — fills the Create workflow form with the Demo B invoice example. Owner: M4. */
import { useTranslations } from 'next-intl';

export interface DemoPrefillProps {
  onPrefill(): void;
}

export function DemoPrefill({ onPrefill }: DemoPrefillProps) {
  const t = useTranslations('wmw.new');
  return (
    <button
      type="button"
      onClick={onPrefill}
      className="rounded-lg border border-dashed border-input px-3 py-1.5 text-sm text-muted-foreground hover:border-primary hover:text-primary focus-visible:outline focus-visible:outline-2"
    >
      {t('prefill')}
    </button>
  );
}
