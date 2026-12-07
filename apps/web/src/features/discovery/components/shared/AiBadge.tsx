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
    return <span className={`${chipClass} border-transparent bg-warning/15 font-semibold text-warning`}>{t('simulated')}</span>;
  }
  if (origin === 'user') {
    return <span className={`${chipClass} border-border bg-background text-muted`}>{t('user')}</span>;
  }
  return null;
}
