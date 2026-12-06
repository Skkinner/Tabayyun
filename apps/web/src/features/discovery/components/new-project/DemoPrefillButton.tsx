'use client';

import { useTranslations } from 'next-intl';
import { secondaryButtonClass } from '../shared/styles';

export interface DemoPrefillButtonProps {
  demo: 'A' | 'C';
  onPrefill: (demo: 'A' | 'C') => void;
  disabled?: boolean;
}

export function DemoPrefillButton({ demo, onPrefill, disabled }: DemoPrefillButtonProps) {
  const t = useTranslations('discovery.newProject');
  return (
    <button type="button" className={secondaryButtonClass} onClick={() => onPrefill(demo)} disabled={disabled}>
      {demo === 'A' ? t('prefillA') : t('prefillC')}
    </button>
  );
}
