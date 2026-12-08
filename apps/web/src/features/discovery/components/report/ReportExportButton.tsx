'use client';

import { useTranslations } from 'next-intl';
import { secondaryButtonClass } from '../shared/styles';

export interface ReportExportButtonProps {
  disabled?: boolean;
  onPrint?: () => void;
}

export function ReportExportButton({ disabled, onPrint }: ReportExportButtonProps) {
  const t = useTranslations('discovery.report');
  return (
    <button type="button" className={secondaryButtonClass} disabled={disabled} onClick={onPrint ?? (() => window.print())}>
      {t('print')}
    </button>
  );
}
