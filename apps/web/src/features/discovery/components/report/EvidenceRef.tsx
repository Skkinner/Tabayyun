'use client';

import { useTranslations } from 'next-intl';
import type { EvidenceItem } from '../../types';
import { chipClass } from '../shared/styles';
import { LtrRuns } from '../shared/LtrRuns';

export interface EvidenceRefProps {
  refId: string;
  item?: EvidenceItem;
  expanded: boolean;
  controls: string;
  onToggle: () => void;
}

export function EvidenceRef({ refId, item, expanded, controls, onToggle }: EvidenceRefProps) {
  const t = useTranslations('discovery.report');
  const missing = !item;
  const tone = missing
    ? 'border-error/50 bg-error/10 text-error'
    : expanded
      ? 'border-primary bg-primary text-primary-foreground'
      : 'border-border bg-background text-text hover:border-primary';
  return (
    <button
      type="button"
      dir="ltr"
      aria-expanded={expanded}
      aria-controls={controls}
      title={missing ? t('evidenceMissing') : item.label}
      onClick={onToggle}
      className={`${chipClass} font-mono transition focus-visible:outline-2 focus-visible:outline-ring ${tone}`}
      data-evidence-ref={refId}
    >
      {refId}
    </button>
  );
}

export function EvidenceDetail({ refId, item, id }: { refId: string; item?: EvidenceItem; id: string }) {
  const t = useTranslations('discovery.report');
  return (
    <div id={id} role="region" aria-label={refId} className="mt-2 rounded-md border border-border bg-background p-3 text-xs print:hidden">
      {item ? (
        <dl className="grid gap-1 tablet:grid-cols-[8rem_minmax(0,1fr)]">
          <dt className="font-semibold text-muted">{item.label}</dt>
          <dd dir="auto" className="whitespace-pre-line text-text">
            <LtrRuns text={item.value} />
          </dd>
          <dt className="font-semibold text-muted">{t('evidenceSource')}</dt>
          <dd dir="auto" className="text-text">
            {item.source}
          </dd>
        </dl>
      ) : (
        <p className="font-medium text-error">{t('evidenceMissing')}</p>
      )}
    </div>
  );
}
