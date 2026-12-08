'use client';
/** ApprovalHistory — every approve / reject decision with its time and note. WBS 4.6.2. Owner: Member 4. */
import { useLocale, useTranslations } from 'next-intl';
import type { ApprovalRecord } from '../../services/wmw.service';

export function ApprovalHistory({ history }: { history: ApprovalRecord[] }) {
  const t = useTranslations('wmw.results.history');
  const locale = useLocale();
  const fmt = new Intl.DateTimeFormat(locale === 'ar' ? 'ar-SA-u-nu-latn-ca-gregory' : 'en', { dateStyle: 'medium', timeStyle: 'short' });
  return (
    <section aria-labelledby="wmw-history-title" className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-history-title" className="font-semibold">
        {t('title')}
      </h2>
      {history.length === 0 ? (
        <p className="text-sm text-muted">{t('empty')}</p>
      ) : (
        <ol className="flex flex-col gap-2 text-sm">
          {[...history].reverse().map((h) => (
            <li key={h.id} className="flex flex-col gap-0.5 border-s-2 border-border ps-3">
              <span className={`font-semibold ${h.decision === 'approved' ? 'text-success' : 'text-error'}`}>{t(h.decision)}</span>
              <time dateTime={h.decidedAt} className="text-xs text-muted">
                {fmt.format(new Date(h.decidedAt))}
              </time>
              {h.note && (
                <span dir="auto" className="text-muted">
                  “{h.note}”
                </span>
              )}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
