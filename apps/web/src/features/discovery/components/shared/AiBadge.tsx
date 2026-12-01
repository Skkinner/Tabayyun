'use client';

import { useTranslations } from 'next-intl';
import type { DiscoveryOrigin } from '../../types';
import { chipClass } from './styles';

export function AiBadge({ origin }: { origin: DiscoveryOrigin | undefined }) {
  const t = useTranslations('discovery.badges');
  if (origin === 'ai') {
    return <span className={`${chipClass} border-primary/40 bg-accent text-accent-foreground`}>{t('ai')}</span>;
  }
  if (origin === 'simulated') {
    return <span className={`${chipClass} border-transparent bg-amber-100 font-semibold text-amber-900`}>{t('simulated')}</span>;
  }
  if (origin === 'user') {
    return <span className={`${chipClass} border-border bg-muted text-muted-foreground`}>{t('user')}</span>;
  }
  return null;
}
