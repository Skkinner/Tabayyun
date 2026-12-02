'use client';
/** SavingsChip — estimated weekly hours, always labelled as an estimate. Owner: M4. */
import { useLocale, useTranslations } from 'next-intl';

export interface SavingsChipProps {
  hours: number | null;
}

export function SavingsChip({ hours }: SavingsChipProps) {
  const t = useTranslations('wmw');
  const locale = useLocale();
  if (hours == null) return <span className="text-muted-foreground">{t('workspace.noSavings')}</span>;
  // Western digits in the UI for both languages (design system, section 11).
  const n = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 1 }).format(hours);
  return (
    <span className="inline-flex items-center gap-1 whitespace-nowrap rounded-full border border-border bg-muted px-2 py-0.5 text-xs font-medium">
      ≈ {t('common.hoursPerWeek', { hours: n })}
      <span className="text-muted-foreground">({t('common.estimate')})</span>
    </span>
  );
}
