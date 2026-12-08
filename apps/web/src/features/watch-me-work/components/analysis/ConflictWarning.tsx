'use client';
/**
 * ConflictWarning — the inputs disagree (e.g. text says 120/day, video shows 11 in 5 min).
 * The user must confirm before continuing. WBS 4.4.3. Owner: Member 4.
 */
import { AlertTriangle } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { AnalysisResult } from '../../services/wmw.service';

export interface ConflictWarningProps {
  conflicts: AnalysisResult['conflicts'];
  confirmed: boolean;
  onConfirm(next: boolean): void;
}

export function ConflictWarning({ conflicts, confirmed, onConfirm }: ConflictWarningProps) {
  const t = useTranslations('wmw.analysis.conflict');
  if (!conflicts.length) return null;
  return (
    <section
      role="alert"
      aria-labelledby="wmw-conflict-title"
      className="flex flex-col gap-2 rounded-lg border border-warning bg-warning/10 p-4"
    >
      <h2 id="wmw-conflict-title" className="flex items-center gap-2 font-semibold">
        <AlertTriangle aria-hidden className="size-5 text-warning" /> {t('title')}
      </h2>
      <ul className="flex flex-col gap-1 text-sm">
        {conflicts.map((c) => (
          <li key={c.field}>
            <span className="font-semibold">{t.has(`field.${c.field}`) ? t(`field.${c.field}`) : c.field}: </span>
            {t('values', { text: c.textValue, observed: c.observedValue })}{' '}
            <span className="text-muted">{c.message}</span>
          </li>
        ))}
      </ul>
      <label className="flex items-center gap-2 text-sm font-semibold">
        <input type="checkbox" checked={confirmed} onChange={(e) => onConfirm(e.target.checked)} className="size-4" />
        {t('confirm')}
      </label>
    </section>
  );
}
