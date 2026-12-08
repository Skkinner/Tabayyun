'use client';
/** ValidationTable — how the script's output compared with the expected file. WBS 4.6.2. Owner: Member 4. */
import { useLocale, useTranslations } from 'next-intl';
import type { AutomationTestResult } from '@/contracts/watch-me-work';

export function ValidationTable({ run }: { run: AutomationTestResult }) {
  const t = useTranslations('wmw.results.validation');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 1 });
  const matched = Math.max(0, run.rowsCompared - run.mismatches);
  const pct = run.rowsCompared ? (matched / run.rowsCompared) * 100 : 0;
  return (
    <section aria-labelledby="wmw-validation-title" className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-validation-title" className="font-semibold">
        {t('title')}
      </h2>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-border text-xs text-muted">
            <th scope="col" className="py-1.5 text-start font-normal">
              {t('check')}
            </th>
            <th scope="col" className="py-1.5 text-end font-normal">
              {t('result')}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr className="border-b border-border">
            <th scope="row" className="py-1.5 text-start font-normal">
              {t('rows')}
            </th>
            <td className="py-1.5 text-end font-semibold tabular-nums">{fmt.format(run.rowsCompared)}</td>
          </tr>
          <tr className="border-b border-border">
            <th scope="row" className="py-1.5 text-start font-normal">
              {t('matched')}
            </th>
            <td className="py-1.5 text-end font-semibold tabular-nums text-success">
              {fmt.format(matched)} ({fmt.format(pct)}%)
            </td>
          </tr>
          <tr>
            <th scope="row" className="py-1.5 text-start font-normal">
              {t('mismatches')}
            </th>
            <td className={`py-1.5 text-end font-semibold tabular-nums ${run.mismatches ? 'text-error' : ''}`}>{fmt.format(run.mismatches)}</td>
          </tr>
        </tbody>
      </table>
      {run.simulated && <p className="text-xs text-warning">{t('simulated')}</p>}
    </section>
  );
}
